# Lesson 20 검증 기록 (apll970502)

> 교육 목적 실습 기록. generate는 실제 LLM 호출이 아닌 합성 규칙이다. Graph 동등성은 정확도 향상을 뜻하지 않는다.

- 실행 HEAD `043ea72` + 공개 저장소 `60e3aa1`에서 chapter05 동기화, `lesson20_lab.py` blob `7a3cc296b391…`
- 환경: StarterKit `.venv` Python 3.12.10, langgraph 1.2.25, 모드 FIXTURE, k=3, 모델 호출 0. 원본 JSON `C:\temp\ch05_raw\`

| 검증 | 증거 | 상태 |
|---|---|---|
| 환경 | 위 버전, Chapter 01/03/04 상대 경로 로드 정상 | PASS |
| STEP (state, reducer, diagram, ask, stream, compare, evaluate) | 모두 종료 코드 0. reducer value B·events [A,B] / diagram start→retrieve→generate→validate→end / stream 순서 retrieve(RETRIEVED)→generate(GENERATED)→validate(COMPLETED) | PASS |
| 자동 테스트 14개 | Ran 14 tests OK | PASS |
| 공통 평가 | Q01~05 direct/graph equivalent 모두 True, answer·evidence_ids·abstention 모두 True, compare equal True | PASS |
| 실패 주입 | retrieve 오류 → ERROR, generate·validate SKIPPED / generate 오류 → ERROR, validate SKIPPED / citation 오류 → validate REJECTED, ABSTAINED "근거 검증 실패로 보류", sources [] | PASS |
| 보류 사례 | 날씨 → ABSTAINED(trace OK) / "안전대 수량" → 모호 보류 / "안전대 실제 수량?" → "지원 범위 밖으로 보류"(물음표 비지원) / "안전대 보유 수량" → search_question "안전대 실제 수량"으로 재작성 후 8개 | PASS |
| 출처 보존 | ask 결과 sources에 document_id·source·page·version·chunk_id 유지 | PASS |
| 기존 API/UI | StarterKit pytest 360 passed | PASS |
| LIVE/Preview | 실행하지 않음 | HOLD |
| 이미지/4시간 리허설 | 자료 없음 | NOT_RUN |
