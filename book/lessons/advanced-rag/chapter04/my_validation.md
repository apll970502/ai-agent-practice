# Lesson 19 검증 기록 (apll970502)

> 교육 목적 실습 기록. Fixture 비교이며 실제 검색 모델·DB·LLM 성능이 아니다. latency_ms는 실제 서비스 지연이 아니다.

- 실행 HEAD `95458d2` (브랜치 `ch02-lcel-integration`), 공개 저장소 `a3a54b1`에서 chapter04 동기화
- `lesson19_lab.py` Git blob `956d334d3b9e…` / 작업 파일 SHA256 `b1eefc2a74b2…` (Windows 체크아웃, CRLF 변환 가능)
- 환경: StarterKit `.venv` Python 3.12.10, langchain-core 1.9.0, langchain-text-splitters 1.2.0, `pip check` 충돌 없음
- 데이터셋 fixture-v1, Top-K 3, 모델 호출 0, 외부 비용 0. 원본 JSON은 `C:\temp\ch04_raw\`에 보존

| 검증 | 증거 | 상태 |
|---|---|---|
| 환경/상대 경로 | 위 버전, Chapter 01 `fixture_rag.py`·Chapter 03 `lesson18_lab.py` 같은 상대 경로에서 로드 | PASS |
| STEP (search×5, ask, rewrite, filter, evaluate, tune) | 모든 명령 종료 코드 0 | PASS |
| 자동 테스트 14개 | `unittest discover … test_lesson19_lab.py` → Ran 14 tests OK | PASS |
| 비교 평가 | 같은 Q01~05·corpus·k=3에서 5개 프로필 모두 hit_at_k 1.0(n=3), MRR 1.0(n=3), coverage 1.0(n=3), answer 1.0(n=3), evidence_ids 1.0(n=5), abstention 1.0(n=5) | PASS (차이 없음) |
| 별도 진단 | paraphrase D01(아래) / rewrite "안전대 보유 수량"→"안전대 실제 수량" / filter: 3건 중 active·fall 조건 통과는 FALL-01 v2 1건(v1 비활성 제외) / tune: k=1 [FALL-01], k=2·3 [FALL-01, FALL-02] | PASS |
| 실제 DB/LLM/검색 모델 | 이 장에서는 실행하지 않음 | HOLD |
| 기존 API/UI | StarterKit `pytest -q tests` 360 passed (같은 세션, 운영 코드 변경 없음) | PASS |
| SVG/4시간 리허설 | 자료 없음 | NOT_RUN |

검색 점수 (질문 "안전대 실제 수량", k=2): baseline FALL-01 0.816 / FALL-02 0.408, keyword 1.921 / 0.940, hybrid·rewrite·improved 0.033 / 0.032 (RRF 순위 점수라 절대값 비교 불가, 순위만 비교).

평균 latency_ms (n=5): baseline 3.951 / keyword 0.093 / hybrid 0.183 / rewrite 0.213 / improved 0.234. baseline이 가장 느린 것은 고정 실행 순서상 첫 실행 초기화 비용이 섞인 것으로, 전략 차이로 해석하지 않는다.

## 별도 진단 D01 (공통 평균에 합산 금지)
질문: 안전대 보유 수량, 기대 FALL-01 / 8개, k=1.

| 전략 | Top1 실제 | 답변 | 보류 | 판정 |
|---|---|---|---|---|
| baseline | FALL-02 (오답 문서) | 근거 부족으로 보류 | True | FAIL (검색 실패, 보류는 안전) |
| keyword | FALL-01 | 근거 부족으로 보류 | True | 검색 PASS / 답변 보류 |
| hybrid | FALL-01 | 근거 부족으로 보류 | True | 검색 PASS / 답변 보류 |
| rewrite | FALL-01 | 안전대 실제 수량 8개 | False | PASS |
| improved | FALL-01 | 안전대 실제 수량 8개 | False | PASS |

해석: 공통 5문항에서는 모든 전략이 만점이라 차이가 안 보였고, "보유"처럼 문서에 없는 표현(paraphrase)에서만 차이가 드러났다. 질문 재작성(rewrite)이 "보유"→"실제"로 바꿔야 답까지 도달했다. 합성 규칙 결과이며 실제 모델에서도 같다고 가정하지 않는다.
