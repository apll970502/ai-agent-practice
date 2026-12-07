"""Personal-schema CRUD test API (api/crud.py): configuration gate, validation, CRUD flow, error masking.

No network: the store is replaced by an in-memory fake through FastAPI dependency overrides.
"""
from datetime import datetime, timezone

import pytest
from fastapi.testclient import TestClient

from api import crud
from api.index import app

client = TestClient(app)
CONFIG = {
    "CRUD_DB_ENABLED": "1",
    "CRUD_DB_SCHEMA": "ax2_tester",
    "CRUD_DB_USER": "ax2_tester_user.projectref",
    "CRUD_DB_PASSWORD": "pw-should-never-leak",
    "CRUD_DB_HOST": "pooler.example.invalid",
}


class MemoryStore:
    def __init__(self):
        self.rows, self.next_id = {}, 1

    def list(self):
        return [self.rows[k] for k in sorted(self.rows, reverse=True)]

    def create(self, content):
        item = {"id": self.next_id, "content": content, "created_at": datetime.now(timezone.utc).isoformat()}
        self.rows[self.next_id] = item
        self.next_id += 1
        return item

    def update(self, item_id, content):
        if item_id not in self.rows:
            return None
        self.rows[item_id] = {**self.rows[item_id], "content": content}
        return self.rows[item_id]

    def delete(self, item_id):
        return self.rows.pop(item_id, None) is not None


class BrokenStore:
    def _fail(self, *args):
        raise RuntimeError("connection to pooler failed for password pw-should-never-leak")

    list = create = update = delete = _fail


@pytest.fixture
def store():
    memory = MemoryStore()
    app.dependency_overrides[crud.get_store] = lambda: memory
    yield memory
    app.dependency_overrides.pop(crud.get_store, None)


@pytest.fixture
def no_crud_env(monkeypatch):
    for key in [*CONFIG, "CRUD_DB_PORT", "CRUD_DB_NAME"]:
        monkeypatch.delenv(key, raising=False)


def test_disabled_by_default(no_crud_env):
    r = client.get("/api/crud/items")
    assert r.status_code == 503
    assert "disabled" in r.json()["detail"]


@pytest.mark.parametrize("override", [
    {"CRUD_DB_PASSWORD": ""},
    {"CRUD_DB_HOST": ""},
    {"CRUD_DB_SCHEMA": "public"},
    {"CRUD_DB_SCHEMA": "ax2_x; drop table y"},
    {"CRUD_DB_PORT": "abc"},
])
def test_incomplete_config_fails_closed(no_crud_env, monkeypatch, override):
    for key, value in {**CONFIG, **override}.items():
        monkeypatch.setenv(key, value)
    connects = []
    monkeypatch.setattr(crud.PgStore, "_run", lambda *a, **k: connects.append(a))
    assert client.get("/api/crud/items").status_code == 503
    assert connects == []


@pytest.mark.parametrize("user", ["postgres.projectref", "ax2_other_user.projectref", "ax2_tester.projectref"])
def test_account_must_match_schema(no_crud_env, monkeypatch, user):
    for key, value in {**CONFIG, "CRUD_DB_USER": user}.items():
        monkeypatch.setenv(key, value)
    r = client.get("/api/crud/items")
    assert r.status_code == 503
    assert "personal account" in r.json()["detail"]


def test_health_reports_config_without_connecting(no_crud_env, monkeypatch):
    connects = []
    monkeypatch.setattr(crud.PgStore, "_run", lambda *a, **k: connects.append(a))
    off = client.get("/api/crud/health")
    assert off.status_code == 200 and off.json()["enabled"] is False and off.json()["configured"] is False

    for key, value in CONFIG.items():
        monkeypatch.setenv(key, value)
    on = client.get("/api/crud/health")
    assert on.status_code == 200
    assert on.json() == {"status": "ok", "enabled": True, "configured": True, "schema": "ax2_tester", "table": "crud_test"}
    assert "pw-should-never-leak" not in on.text and "ax2_tester_user" not in on.text

    monkeypatch.setenv("CRUD_DB_PASSWORD", "")
    bad = client.get("/api/crud/health").json()
    assert bad["enabled"] is True and bad["configured"] is False and "reason" in bad
    assert connects == []


def test_valid_config_builds_store(no_crud_env, monkeypatch):
    for key, value in CONFIG.items():
        monkeypatch.setenv(key, value)
    cfg = crud.settings()
    assert cfg["schema"] == "ax2_tester" and cfg["port"] == 5432 and cfg["dbname"] == "postgres"
    assert isinstance(crud.get_store(), crud.PgStore)


def test_crud_flow(store):
    created = client.post("/api/crud/items", json={"content": "  Advanced RAG CRUD Test  "})
    assert created.status_code == 201
    item = created.json()
    assert item["content"] == "Advanced RAG CRUD Test"

    listed = client.get("/api/crud/items").json()
    assert listed["count"] == 1 and listed["items"][0]["id"] == item["id"]

    updated = client.put(f"/api/crud/items/{item['id']}", json={"content": "수정된 내용"})
    assert updated.status_code == 200 and updated.json()["content"] == "수정된 내용"

    deleted = client.delete(f"/api/crud/items/{item['id']}")
    assert deleted.status_code == 200 and deleted.json() == {"deleted": item["id"]}
    assert client.get("/api/crud/items").json()["count"] == 0


def test_missing_item_is_404(store):
    assert client.put("/api/crud/items/999", json={"content": "x"}).status_code == 404
    assert client.delete("/api/crud/items/999").status_code == 404


@pytest.mark.parametrize("body", [{"content": ""}, {"content": "   "}, {"content": "x" * 501}, {}])
def test_invalid_content_is_422(store, body):
    assert client.post("/api/crud/items", json=body).status_code == 422
    assert store.rows == {}


@pytest.mark.parametrize("item_id", ["0", "-1", "abc"])
def test_invalid_id_is_422(store, item_id):
    assert client.put(f"/api/crud/items/{item_id}", json={"content": "x"}).status_code == 422
    assert client.delete(f"/api/crud/items/{item_id}").status_code == 422


def test_store_error_is_masked():
    app.dependency_overrides[crud.get_store] = lambda: BrokenStore()
    try:
        responses = [client.get("/api/crud/items"),
                     client.post("/api/crud/items", json={"content": "x"}),
                     client.put("/api/crud/items/1", json={"content": "x"}),
                     client.delete("/api/crud/items/1")]
    finally:
        app.dependency_overrides.pop(crud.get_store, None)
    for r in responses:
        assert r.status_code == 503
        assert r.headers["X-Trace-Id"] in r.json()["detail"]
        assert "pw-should-never-leak" not in r.text and "pooler" not in r.text


def test_query_route_unchanged(store):
    r = client.post("/api/query", json={"question": "예방"})
    assert r.status_code == 200 and r.json()["mode"] == "MOCK"
