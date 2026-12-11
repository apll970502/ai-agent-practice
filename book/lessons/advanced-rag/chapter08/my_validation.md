# Lesson 23 검증 기록 (apll970502)

> 교육 목적 실습 기록. Ledger는 프로세스 로컬 순차 시뮬레이션이며 영속성·동시성 보장이 아니다.

- 공개 저장소 `60e3aa1`에서 chapter08 동기화, `lesson23_lab.py` blob `52a8a2f53c9a…`, FIXTURE, 모델 호출 0. 원본 JSON `C:\temp\ch08_raw\`

| 항목 | 증거 | 판정 |
|---|---|---|
| 재시도·타임아웃·호출 예산 | transient: 1차 TRANSIENT → BACKOFF 0.005s → 2차 성공 / timeout: 1차 TIMEOUT → 재시도 성공 / fallback: keyword 2회 실패 → hybrid로 전환 성공(3회) / permanent: 재시도 없이 TOOL_ERROR 보류 / deadline 0: 호출 0회 DEADLINE_EXCEEDED 보류 | PASS |
| 시도별 출처 감사와 최종 인용 분리 | evidence_trace에 call_id·tool·attempt·error·sources 기록, 실패 시도는 sources [] / citation: 검색 기록에 FALL-01이 남아도 최종 sources [] EVIDENCE_MISMATCH | PASS |
| 근거 충돌·입력 차단 | conflict → EVIDENCE_CONFLICT 보류 / guard: INJECTION_MARKER, INVALID_INPUT 차단, 정상 입력 통과(null) | PASS |
| 승인·중복 게시·복구 | approve → APPROVED·PUBLISHED 1 / reject → REJECTED·BLOCKED 0 / ledger: PUBLISHED → 같은 키 재요청 REPLAYED(중복 게시 없음) → 다른 내용 같은 키 KEY_CONFLICT / recovery: 재실행 시 캐시 재생, 추가 검색 0회 | PASS |
| 평가 | Q01~05 정답·출처·보류 모두 True, 이전 장과 호출 수 동일 | PASS |
| unittest 회귀 | Ran 22 tests OK, StarterKit pytest 360 passed | PASS |
| 실제 인증·LIVE·Supabase·PDF·배포 E2E | 실행하지 않음 | HOLD |
