"""Chapter 02 B5: plain-Python route -> retrieve -> LCEL chain (prompt | model | PydanticOutputParser) + source check.
Offline only: every provider call goes to a mock transport; real network access fails the test."""
import json

import httpx
import pytest
from fastapi.testclient import TestClient
from langchain_core.messages import AIMessage
from langchain_core.runnables import RunnableLambda

import api.index as poc
from scripts import personal_db
from tests.offline_helpers import CHUNK_PREFIX, TOKEN, offline, upstream  # noqa: F401 (fixtures)

GOOD_ID = f"{CHUNK_PREFIX}:3:0"
EVIDENCE = [{"id": GOOD_ID, "source": "doc.pdf", "page": 3, "content": "근거 {question} {unknown}"}]
STATE = {"question": "안전대 점검 {x}", "live": True, "route": "prevention", "evidence": EVIDENCE}


@pytest.fixture(autouse=True)
def legacy(monkeypatch):
    for k in ("RAG_DATA_MODE", "ONLINE_INGEST_MODE", "RETRIEVAL_RPC"):
        monkeypatch.delenv(k, raising=False)


def model_replies(monkeypatch, up, content):
    """Same mock upstream, but the Chat model answers with `content` (a dict becomes JSON text)."""
    text = content if isinstance(content, str) else json.dumps(content, ensure_ascii=False)

    def handler(request):
        r = up.handler(request)
        if request.url.path.endswith("/chat/completions") and r.status_code == 200:
            body = json.loads(r.content)
            body["choices"][0]["message"]["content"] = text
            return httpx.Response(200, json=body)
        return r
    monkeypatch.setattr(poc, "_transport", lambda: httpx.MockTransport(handler))


def live(q="안전대 점검"):
    return TestClient(poc.app).post("/api/query", json={"question": q, "live": True},
                                    headers={"Authorization": "Bearer " + TOKEN})


# prompt: the Gate B system text, question, route and evidence are kept (braces stay data, not template fields)
def test_prompt_keeps_legacy_messages_and_adds_format_instructions():
    value = (RunnableLambda(poc.build_prompt_input) | poc.answer_prompt()).invoke(STATE)
    msgs = [(m.type, m.content) for m in value.to_messages()]
    assert msgs[:2] == [("system", poc.LEGACY_SYSTEM), ("human", poc.build_messages(STATE)[1][1])]
    assert msgs[2][0] == "system" and '"abstained"' in msgs[2][1]
    assert "{unknown}" in json.loads(msgs[1][1])["evidence"][0]["content"]


def test_chain_is_prompt_model_parser():
    fake = RunnableLambda(lambda v: AIMessage(content=json.dumps({"answer": "8개", "sources": [GOOD_ID], "abstained": False})))
    out = poc.answer_chain(fake).invoke(STATE)
    assert isinstance(out["parsed"], poc.Answer) and out["parsed"].sources == [GOOD_ID]
    assert isinstance(out["message"], AIMessage)


# B5 required test 1: normal answer, source/page/id kept, existing fields unchanged (field added only)
def test_1_normal_answer(monkeypatch, upstream):
    model_replies(monkeypatch, upstream, {"answer": "합성 답변", "sources": [GOOD_ID], "abstained": False})
    r = live()
    body = r.json()
    assert r.status_code == 200 and body["answer"] == "합성 답변"
    assert {"mode", "route", "answer", "sources", "usage"} <= set(body)
    assert body["citation_check"]["valid"] is True and body["citation_check"]["reason"] == "OK"
    assert body["citation_check"]["cited"] == [{"id": GOOD_ID, "source": "doc.pdf", "page": 3}]
    assert [s["page"] for s in body["sources"]] == [3, 1, 2]
    assert body["usage"]["llm_calls"] == 1 and len(upstream.chat_req) == 1
    sent = json.loads(upstream.chat_req[0].content)["messages"]
    assert sent[0]["content"] == poc.LEGACY_SYSTEM


# B5 required test 2: an ID that is not one of THIS request's candidates is rejected -> answer withheld
def test_2_unknown_source_rejected(monkeypatch, upstream):
    model_replies(monkeypatch, upstream, {"answer": "지어낸 답", "sources": ["FALL-99", GOOD_ID], "abstained": False})
    body = live().json()
    assert body["citation_check"]["valid"] is False and body["citation_check"]["unknown"] == ["FALL-99"]
    assert "지어낸 답" not in body["answer"] and "보류" in body["answer"]


@pytest.mark.parametrize("reply,reason", [
    ("답변 [" + GOOD_ID + "]", "PARSE_ERROR"),                                      # not JSON -> not retried, withheld
    ({"answer": "출처 없음", "sources": [], "abstained": False}, "MISSING_SOURCES"),
    ({"answer": "보류", "sources": [GOOD_ID], "abstained": True}, "ABSTAINED_WITH_SOURCES"),
    ({"answer": "x", "sources": [GOOD_ID], "abstained": "false"}, "PARSE_ERROR"),    # strict bool
])
def test_2b_contract_violations_fail_closed(monkeypatch, upstream, reply, reason):
    model_replies(monkeypatch, upstream, reply)
    body = live().json()
    assert body["citation_check"]["reason"] == reason and body["citation_check"]["valid"] is False
    assert len(upstream.chat_req) == 1


# B5 required test 3: empty evidence -> withheld, Chat model called 0 times
def test_3_empty_evidence_holds_without_model_call(monkeypatch, upstream):
    monkeypatch.setattr(poc, "retrieve", lambda s: {"evidence": [], "usage": {"embedding_calls": 1, "llm_calls": 0}})
    body = live().json()
    assert body["sources"] == [] and "보류" in body["answer"]
    assert body["usage"]["llm_calls"] == 0 and not upstream.chat_req and "citation_check" not in body


# B5 required test 4: personal DB account/schema mismatch is blocked before any connection
@pytest.mark.parametrize("user,schema", [
    ("ax2_other_user.ref", "ax2_mine"), ("postgres.ref", "ax2_mine"), ("ax2_mine.ref", "ax2_mine"), ("", "ax2_mine")])
def test_4_personal_db_account_mismatch_holds(monkeypatch, user, schema):
    monkeypatch.setenv("DB_USER", user)
    monkeypatch.setenv("DB_SCHEMA", schema)
    with pytest.raises(ValueError, match="HOLD"):
        personal_db.PersonalDb()


def test_4b_personal_db_own_account_accepted(monkeypatch):
    monkeypatch.setenv("DB_USER", "ax2_mine_user.projectref")
    monkeypatch.setenv("DB_SCHEMA", "ax2_mine")
    assert personal_db.PersonalDb().schema == "ax2_mine"


# B5 required test 5: LIVE_MAX_REQUESTS exceeded -> 429 before any embedding or Chat call
def test_5_call_limit_blocks_before_provider(monkeypatch, upstream):
    model_replies(monkeypatch, upstream, {"answer": "a", "sources": [GOOD_ID], "abstained": False})
    monkeypatch.setenv("LIVE_MAX_REQUESTS", "1")
    assert live().status_code == 200
    emb, chat = len(upstream.emb_req), len(upstream.chat_req)
    assert live().status_code == 429
    assert (len(upstream.emb_req), len(upstream.chat_req)) == (emb, chat) == (1, 1)


# B5 required test 6: model failure -> exactly one Chat request (no retry, no fallback model), 503 without secrets
def test_6_model_failure_no_retry(upstream):
    upstream.chat = 500
    r = live()
    assert r.status_code == 503 and len(upstream.chat_req) == 1
    assert upstream.created["chat"]["max_retries"] == 0 and upstream.created["chat"]["model"] == "test-chat-model"
    assert "placeholder-openai-key" not in r.text


# MOCK contract unchanged: no provider call, no new field
def test_mock_response_unchanged(upstream):
    body = TestClient(poc.app).post("/api/query", json={"question": "법령"}).json()
    assert set(body) == {"mode", "route", "answer", "sources", "usage"}
    assert body["sources"] == [] and not upstream.chat_req and not upstream.emb_req


# Chapter 02 runs no LangGraph: query() uses the plain-Python pipeline
def test_query_uses_plain_python_pipeline():
    assert not hasattr(poc, "graph") and isinstance(poc.pipeline, poc._Pipeline)
