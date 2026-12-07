"""Personal-schema CRUD test API (AX 2기 Supabase STEP 10). Separate paths /api/crud/*; /api/query is unchanged.

Off unless CRUD_ENABLED=1. It connects with the student's own DB account through the Supabase pooler (never the
service role key or the shared admin account) and only touches <DB_SCHEMA>.crud_test. Configuration is read from the
environment at request time (variable names from the instructor's STEP 03-2 .env); the password is never logged or
returned. Locally: python -m uvicorn api.index:app --host 127.0.0.1 --port 8000 --env-file .env

  CRUD_ENABLED  "1" to enable (anything else answers 503)
  DB_SCHEMA     personal schema, e.g. ax2_myid
  DB_USER       pooler user <schema>_user.<project-ref>; an account that does not match the schema is refused
  DB_PASSWORD   personal DB password
  DB_HOST       pooler host
  DB_PORT       default 5432
  DB_NAME       default postgres
  DB_SSLMODE    default require; only require / verify-ca / verify-full are accepted
"""
import logging
import os
import re
import uuid
from typing import Annotated, Protocol

from fastapi import APIRouter, Depends, HTTPException, Path
from pydantic import BaseModel, Field, field_validator

log = logging.getLogger("instructor_poc.crud")
router = APIRouter(prefix="/api/crud")

TABLE = "crud_test"
LIST_LIMIT = 50
SCHEMA_PATTERN = re.compile(r"ax2_[a-z0-9_]{1,50}")
SSL_MODES = ("require", "verify-ca", "verify-full")
CONNECT_TIMEOUT_S = 10


class ItemIn(BaseModel):
    content: str = Field(min_length=1, max_length=500)

    @field_validator("content")
    @classmethod
    def not_blank(cls, v: str) -> str:
        if not v.strip():
            raise ValueError("content must contain visible characters")
        return v.strip()


class Store(Protocol):
    def list(self) -> list[dict]: ...
    def create(self, content: str) -> dict: ...
    def update(self, item_id: int, content: str) -> dict | None: ...
    def delete(self, item_id: int) -> bool: ...


def settings() -> dict:
    """Validated connection settings. Fails closed (503) before any connection attempt."""
    if os.getenv("CRUD_ENABLED") != "1":
        raise HTTPException(503, "CRUD DB disabled (set CRUD_ENABLED=1 with the personal DB account)")
    schema = (os.getenv("DB_SCHEMA") or "").strip()
    user = (os.getenv("DB_USER") or "").strip()
    host = (os.getenv("DB_HOST") or "").strip()
    password = os.getenv("DB_PASSWORD") or ""
    port = (os.getenv("DB_PORT") or "5432").strip()
    sslmode = (os.getenv("DB_SSLMODE") or "require").strip()
    if (not SCHEMA_PATTERN.fullmatch(schema) or not host or not password or not port.isdigit()
            or sslmode not in SSL_MODES):
        raise HTTPException(503, "CRUD DB not configured")
    if user.split(".", 1)[0] != f"{schema}_user":
        raise HTTPException(503, "CRUD DB user must be the personal account of DB_SCHEMA")
    return {"schema": schema, "user": user, "password": password, "host": host, "port": int(port),
            "dbname": (os.getenv("DB_NAME") or "postgres").strip(), "sslmode": sslmode}


def _item(row) -> dict:
    item_id, content, created_at = row
    return {"id": item_id, "content": content, "created_at": created_at.isoformat() if created_at else None}


class PgStore:
    """psycopg 3, one short connection per request (serverless-friendly); commits when the block succeeds."""

    def __init__(self, cfg: dict):
        self.cfg = cfg

    def _run(self, statement: str, params: tuple, fetch: str):
        import psycopg
        from psycopg import sql
        query = sql.SQL(statement).format(table=sql.Identifier(self.cfg["schema"], TABLE))
        with psycopg.connect(host=self.cfg["host"], port=self.cfg["port"], dbname=self.cfg["dbname"],
                             user=self.cfg["user"], password=self.cfg["password"], sslmode=self.cfg["sslmode"],
                             connect_timeout=CONNECT_TIMEOUT_S) as conn:
            with conn.cursor() as cur:
                cur.execute(query, params)
                return cur.fetchall() if fetch == "all" else cur.fetchone()

    def list(self) -> list[dict]:
        rows = self._run("SELECT id, content, created_at FROM {table} ORDER BY id DESC LIMIT %s", (LIST_LIMIT,), "all")
        return [_item(r) for r in rows]

    def create(self, content: str) -> dict:
        return _item(self._run("INSERT INTO {table} (content) VALUES (%s) RETURNING id, content, created_at",
                               (content,), "one"))

    def update(self, item_id: int, content: str) -> dict | None:
        row = self._run("UPDATE {table} SET content = %s WHERE id = %s RETURNING id, content, created_at",
                        (content, item_id), "one")
        return _item(row) if row else None

    def delete(self, item_id: int) -> bool:
        return self._run("DELETE FROM {table} WHERE id = %s RETURNING id", (item_id,), "one") is not None


def get_store() -> Store:
    return PgStore(settings())


def _failed(exc: Exception, action: str) -> HTTPException:
    # Error type and action only: driver messages can echo connection details.
    trace_id = uuid.uuid4().hex
    log.error("trace=%s status=ERROR crud=%s error_type=%s", trace_id, action, type(exc).__name__)
    return HTTPException(503, f"CRUD DB request failed (trace_id={trace_id})", headers={"X-Trace-Id": trace_id})


ItemId = Annotated[int, Path(gt=0, le=2**63 - 1)]


@router.get("/health")
def crud_health():
    """Configuration status only: never connects to the DB and never returns the account or password."""
    if os.getenv("CRUD_ENABLED") != "1":
        return {"status": "ok", "enabled": False, "configured": False, "table": TABLE}
    try:
        cfg = settings()
    except HTTPException as exc:
        return {"status": "ok", "enabled": True, "configured": False, "reason": exc.detail, "table": TABLE}
    return {"status": "ok", "enabled": True, "configured": True, "schema": cfg["schema"], "table": TABLE}


@router.get("/items")
def list_items(store: Store = Depends(get_store)):
    try:
        items = store.list()
    except Exception as exc:  # noqa: BLE001
        raise _failed(exc, "read") from None
    return {"items": items, "count": len(items), "limit": LIST_LIMIT}


@router.post("/items", status_code=201)
def create_item(body: ItemIn, store: Store = Depends(get_store)):
    try:
        return store.create(body.content)
    except Exception as exc:  # noqa: BLE001
        raise _failed(exc, "create") from None


@router.put("/items/{item_id}")
def update_item(item_id: ItemId, body: ItemIn, store: Store = Depends(get_store)):
    try:
        item = store.update(item_id, body.content)
    except Exception as exc:  # noqa: BLE001
        raise _failed(exc, "update") from None
    if item is None:
        raise HTTPException(404, f"Item {item_id} not found")
    return item


@router.delete("/items/{item_id}")
def delete_item(item_id: ItemId, store: Store = Depends(get_store)):
    try:
        deleted = store.delete(item_id)
    except Exception as exc:  # noqa: BLE001
        raise _failed(exc, "delete") from None
    if not deleted:
        raise HTTPException(404, f"Item {item_id} not found")
    return {"deleted": item_id}
