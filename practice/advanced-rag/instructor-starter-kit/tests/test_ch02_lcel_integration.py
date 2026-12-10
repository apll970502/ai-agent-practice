"""Chapter 02 B5: LCEL answer chain + citation contract + personal DB account check. Offline only."""
import json

import pytest
from fastapi.testclient import TestClient
from langchain_core.messages import AIMessage
from langchain_core.runnables import RunnableLambda

import api.index as poc
from scripts import personal_db
from tests.offline_helpers import CHUNK_PREFIX, TOKEN, offline, upstream  # noqa: F401 (fixtures)

EVIDENCE = [{"id": f"{CHUNK_PREFIX}:3:0", "source": "doc.pdf", "page": 3, "content": "근거 {question} {unknown}"}]
STATE = {"question": "안전대 점검 {x}", "live": True, "route": "prevention", "evidence": EVIDENCE}


@pytest.fixture(autouse=True)
def legacy(monkeypatch):
    for k in ("RAG_DATA_MODE", "ONLINE_INGEST_MODE", "RETRIEVAL_RPC"):
        monkeypatch.delenv(k, raising=False)


def live(q):
    return TestClient(poc.app).post("/api/query", json={"question": q, "live": True},
                                    headers={"Authorization": "Bearer " + TOKEN})


# 1. same messages as before: the LCEL prompt reproduces the Gate B prompt exactly, braces included
def test_chain_prompt_matches_legacy_messages_with_braces():
    value = (RunnableLambda(poc.build_prompt_input) | poc.answer_prompt()).invoke(STATE)
    sent = [(m.type, m.content) for m in value.to_messages()]
    assert sent == [("system", poc.LEGACY_SYSTEM), ("human", poc.build_messages(STATE)[1][1])]
    assert "{unknown}" in json.loads(sent[1][1])["evidence"][0]["content"]


# 2. the chain is prompt | model, and the model receives exactly those messages
def test_answer_chain_passes_messages_to_model():
    seen = []
    fake = RunnableLambda(lambda v: seen.append(v.to_messages()) or AIMessage(content="ok"))
    assert poc.answer_chain(fake).invoke(STATE).content == "ok"
    assert [m.type for m in seen[0]] == ["system", "human"]


# 3. citation contract: only this request's candidates are accepted
def test_citation_check_rejects_unknown_ids():
    ok = poc.citation_check(f"8개 [출처: {CHUNK_PREFIX}:3:0]", EVIDENCE)
    assert ok == {"cited": [f"{CHUNK_PREFIX}:3:0"], "unknown": [], "valid": True}
    bad = poc.citation_check("8개 [출처: FAKE-01, " + "a" * 64 + ":9:0]", EVIDENCE)
    assert bad["valid"] is False and bad["unknown"] == ["FAKE-01", "a" * 64 + ":9:0"]
    assert poc.citation_check("근거에 없어 보류합니다.", EVIDENCE) == {"cited": [], "unknown": [], "valid": True}


# 4. LIVE path still works end to end (mock transport) and adds citation_check without changing other fields
def test_live_query_uses_chain_and_adds_citation_check(upstream):
    body = live("안전대 점검").json()
    assert body["mode"] == "LIVE" and body["usage"]["llm_calls"] == 1 and len(upstream.chat_req) == 1
    assert body["citation_check"] == {"cited": [f"{CHUNK_PREFIX}:3:0"], "unknown": [], "valid": True}
    sent = json.loads(upstream.chat_req[0].content)["messages"]
    assert sent[0]["content"] == poc.LEGACY_SYSTEM


# 5. MOCK contract unchanged: no provider call, no new field
def test_mock_response_unchanged(upstream):
    body = TestClient(poc.app).post("/api/query", json={"question": "법령"}).json()
    assert set(body) == {"mode", "route", "answer", "sources", "usage"}
    assert body["sources"] == [] and not upstream.chat_req and not upstream.emb_req


# 6. personal DB: a mismatched account/schema fails closed before any connection
@pytest.mark.parametrize("user,schema", [
    ("ax2_other_user.ref", "ax2_mine"), ("postgres.ref", "ax2_mine"), ("ax2_mine.ref", "ax2_mine"), ("", "ax2_mine")])
def test_personal_db_account_mismatch_holds(monkeypatch, user, schema):
    monkeypatch.setenv("DB_USER", user)
    monkeypatch.setenv("DB_SCHEMA", schema)
    with pytest.raises(ValueError, match="HOLD"):
        personal_db.PersonalDb()


def test_personal_db_own_account_accepted(monkeypatch):
    monkeypatch.setenv("DB_USER", "ax2_mine_user.projectref")
    monkeypatch.setenv("DB_SCHEMA", "ax2_mine")
    assert personal_db.PersonalDb().schema == "ax2_mine"
