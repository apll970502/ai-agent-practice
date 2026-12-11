# Lesson 21 검증 기록 (apll970502)

> 교육 목적 실습 기록. InMemorySaver와 합성 owners는 실제 영속 저장·인증이 아니다.

- 공개 저장소 `60e3aa1`에서 chapter06 동기화, `lesson21_lab.py` blob `a820c76f1571…`, langgraph 1.2.25, FIXTURE, 모델 호출 0. 원본 JSON `C:\temp\ch06_raw\`

| 항목 | 증거 | 판정 |
|---|---|---|
| 조건부 라우팅 및 오류 경로 | route: route→retrieve→generate→validate, COMPLETED / 날씨는 route→abstain / diagram에 route→abstain·retrieve 분기, retrieve·generate→end 오류 경로 / command "routed->finished" | PASS |
| 출처 이력 보존 및 현재 근거 초기화 | memory: 3번째 질문(날씨) 시 현재 sources [] 로 초기화, source_history에 1·2번째 질문의 FALL-01·FALL-02 출처 보존, 과거 출처를 현재 근거로 재사용하지 않음 | PASS |
| 스레드 격리·메모리 재시작 한계 | checkpoint: 스레드 A(실제 수량)·B(필요 수량) 독립 / isolation: cross_access BLOCKED / restart: 새 저장소는 history 0 → persistence memory_only | PASS |
| 승인 대기·재개 | 모두 WAITING(interrupt, published 0)에서 시작 → approve: APPROVED published 1 / reject: REJECTED published 0 / invalid: INVALID_INPUT_BLOCKED, 계속 대기 | PASS |
| 평가 | Q01~03 COMPLETED, Q04·05 ABSTAINED, answer·evidence·abstention 및 이전 장과 보류 동일 True | PASS |
| unittest 회귀 | Ran 20 tests OK, StarterKit pytest 360 passed | PASS |
| LIVE·실제 인증·DB 영속화·Storage·브라우저 E2E | 실행하지 않음 | HOLD |
