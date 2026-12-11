# Lesson 24 검증 기록 (apll970502) — provenance_validation_addendum 결과

> 교육 목적 실습 기록. 합성 corpus와 규칙 기반 전문 역할이며 독립 LLM Agent·원격 MCP 인증·실제 PDF 업로드가 아니다.

- 공개 저장소 `60e3aa1`에서 chapter09 동기화, `lesson24_lab.py` blob `dfe1f7f04a0d…`, StarterKit `.venv` Python 3.12.10, mcp 1.30.0, langgraph 1.2.25. 원본 JSON `C:\temp\ch09_raw\`
- 질문: "안전대 실제 수량과 관리 절차"

| 항목 | 결과 | 실행 환경/커밋 SHA | 실제 출력 |
|---|---|---|---|
| 순차/병렬 출처 인계 | PASS | 로컬 Windows, `60e3aa1` | plan: fall-1(fall)·management-1(management) / sequential·parallel 모두 답 "안전대 실제 수량 8개; 관리 절차 기록 확인", sources FALL-01 p1·MGMT-01 p2 동일 |
| 역할별 권한·예산 | PASS | 동일 | invalid: FORBIDDEN_TOOL·UNSUPPORTED_QUERY·INVALID_ARGS 모두 호출 0 / budget 1: 도구 실행 전 BUDGET_EXHAUSTED, calls 0 |
| 부분 실패·충돌·인용 변조 | PASS | 동일 | parallel + management 실패 → PARTIAL_FAILURE 보류, sources [] / conflict → EVIDENCE_CONFLICT / citation → EVIDENCE_MISMATCH, 모두 sources [] |
| unittest 및 평가 | PASS | 동일 | Ran 18 tests OK / evaluate single·sequential·parallel 모두 정답·출처·보류 True / optimize: 동적 계획 호출 1·1·2·0·0 vs 항상 2회 |
| MCP stdio | PASS | 로컬 stdio(외부 네트워크 없음) | `lesson24_mcp_client.py` 종료 코드 0, tools/list = ["search_fall"]만 노출, tools/call isError False, FALL-01 근거 반환, 세션 정상 종료 |
| 실제 PDF/Storage 접근 | NOT_RUN | — | 승인된 Storage 환경 없음 |
