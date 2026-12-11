# Lesson 22 검증 기록 (apll970502)

> 교육 목적 실습 기록. 도구 호출은 합성 규칙이며 실제 LLM 에이전트가 아니다.

- 공개 저장소 `60e3aa1`에서 chapter07 동기화, `lesson22_lab.py` blob `909672063b09…`, FIXTURE, 모델 호출 0. 원본 JSON `C:\temp\ch07_raw\`

| 검증 | 증거 | 상태 |
|---|---|---|
| 도구 스키마 및 잘못된 입력 차단 | keyword_search·hybrid_search 스키마(query 1~1000자, k 1~3, 추가 필드 금지) / invalid 4건: UNKNOWN_TOOL 1, INVALID_ARGS 3 | PASS |
| 복합 질문의 도구 호출별 출처 | "실제 수량과 관리 절차": call-1 keyword→MGMT-01, call-2 hybrid→MGMT-01·FALL-01·FALL-02, 최종 sources MGMT-01·FALL-01, 답 "관리 절차 기록 확인; 안전대 실제 수량 8개" | PASS |
| 호출 예산 및 오류 처리 | budget 1 → BUDGET_EXHAUSTED 보류 / transient → keyword 실패 후 hybrid로 복구, COMPLETED / permanent → TOOL_ERROR, 출처 이력 비어 있음 | PASS |
| 인용 검증 실패와 최종 인용 분리 | citation 오류: evidence_trace에는 FALL-01 검색 이력이 남지만 최종 sources [] , EVIDENCE_MISMATCH 보류 | PASS |
| 평가·비교 | Q01~03 EVIDENCE_COMPLETE(도구 1·1·2회), Q04·05 UNSUPPORTED 보류, 모두 정답·출처·보류 True / compare: 이전 장과 답·출처 동일 | PASS |
| unittest 회귀 | Ran 19 tests OK, StarterKit pytest 360 passed | PASS |
| LIVE·Supabase·PDF Storage·브라우저 E2E | 실행하지 않음 | HOLD |
