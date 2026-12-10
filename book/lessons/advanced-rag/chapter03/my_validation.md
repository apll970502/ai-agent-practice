# Lesson 18 검증 기록 (apll970502)

> 교육 목적 실습 기록. Fixture는 8차원 규칙 임베딩·메모리 저장소이며 실제 RAG 정확도가 아니다.

- 코드: 공개 저장소 `a3a54b1`에서 chapter03 동기화, 개인 브랜치 `ch02-lcel-integration`
- 날짜: 2026-12-10 / 모드: FIXTURE (모델·DB·네트워크 호출 0)
- 환경: StarterKit `.venv` Python 3.12.10, langchain-core 1.9.0 / langchain-text-splitters 1.2.0 / pypdf 6.21.4 / pypdfium2 5.15.2, `pip check` 충돌 없음
- 청크 설정·Top-K: RecursiveCharacterTextSplitter(합성 문서 1청크씩), 검색 k=2, 평가 top_k 3, 임베딩 8차원 규칙

| 항목 | 증거 | 상태 |
|---|---|---|
| 환경 | 위 버전, No broken requirements found | PASS |
| STEP (load~manifest 11개 명령) | 모두 종료 코드 0. load 3문서 / metadata document_id·source·page·version / split 3청크 + start_index·chunk_id(SHA256) / embed 8차원 / store 3 memory_only / search FALL-01 0.816, FALL-02 0.408 / retrieve 3 / prompt system+human(검색 후보 JSON) / ask "안전대 실제 수량 8개" + 출처 / evaluate / manifest unchanged A·new C·changed B·removed D | PASS |
| 15 unittest | `unittest test_lesson18_lab` → Ran 15 tests OK | PASS |
| PDF 품질 | 공개 KOSHA 교육자료 D18(`안전대_웹용.pdf`, SHA256 `d0b34baa0353…`, 3쪽, 이미 승인·사용한 문서). pypdf: 글자 수 381/512/707로 정상처럼 보이나 hangul_ratio 0.039/0.037/0.061 → 한글 깨짐. pypdfium2: 394/505/710자, hangul_ratio 0.845/0.888/0.910 → 정상. 원문 대조는 Chapter 01에서 3쪽 점검표로 수동 확인함 | PASS(pypdfium2) / pypdf FAIL 기록 |
| pgvector | Chapter 02 B0 `check_personal_db.py` 읽기 전용: 본인 계정·Schema, 벡터 3개, 자기 거리 0.0 | PASS(읽기) |
| 공통 평가 | Q01~03 hit_at_k True·coverage 1.0, Q04·Q05 무관/모호 → 분모 제외(null), 5문항 answer·evidence_ids·abstention 모두 True, model_api_calls 0 | PASS |
| 실제 인용 검증 | Fixture는 ID 일치만 평가. 실제 원문 인용 대조는 Chapter 01 LIVE 4문항에서 수행 | PASS(LIVE 기록 참조) |
| 기존 API/UI | StarterKit `pytest -q tests` 360 passed | PASS |
| Vercel Preview (필수) | PR #2 배포 success, Preview는 Vercel 배포 보호(302 로그인)로 비로그인 확인 불가. production(MOCK) health ok·법령 regulation·예방 prevention | PASS(배포)/UI 확인 HOLD |
| LIVE (선택) | Chapter 03 범위에서는 실행하지 않음 | NOT_RUN |
| 이미지/4시간 리허설 | 해당 자료 없음 | NOT_RUN |

- 핵심 관찰: pypdf는 글자 수만 보면 정상이지만 한글이 깨진다. 글자 수가 아니라 한글 비율과 원문 대조로 품질을 판단해야 한다.
- evidence_ids_correct는 출처 ID 일치만 본다. 원문 근거 검증을 대신하지 않는다.
- 비밀키·원문 전문은 기록하지 않았다.
