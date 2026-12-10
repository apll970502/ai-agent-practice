# Chapter 02 학생용 검증 기록 (apll970502)

> 교육 목적 실습 기록. 합성(FIXTURE) 결과는 실제 모델 정확도나 현장 안전성을 뜻하지 않는다.

- 환경: Windows 11, 개인 Fork `apll970502/ai-agent-practice` 브랜치 `day1-ui`
- Python 경로: `practice\advanced-rag\instructor-starter-kit\.venv\Scripts\python.exe` (3.12.10)
- 패키지: langchain-core 1.9.0 / pydantic 2.14.4 / langchain-openai 1.8.6, `pip check` 충돌 없음
- 코드 SHA: `f1bc4a7` (chapter02 파일은 공개 저장소에서 동기화한 `5a6c2f2` 기준)
- 실행 일시: 2026-12-09 ~ 12-10
- LIVE 범위: 학생 요청으로 B2 1회, B6 1회, B4 합성 Trace 1회 (개인 키·개인 프로젝트)

| STEP | 실제 출력·오류·복구 | 판정 |
|---|---|---|
| 01 | .venv python 경로 확인, 버전 3종 일치, No broken requirements found | PASS |
| B0 | `check_personal_db.py`: vector (3, 0.0) / ax2_apll970502_user · ax2_apll970502 일치 / rag_table True / chunks 3 (읽기 전용) | PASS |
| 02 | system "교육용 합성 자료만 사용. 근거 부족 시 보류." / human "안전대 실제 수량" / 호출 0 | PASS |
| 03 | human만 "실제 수량"→"필요 수량"으로 변경. `PROMPT.invoke({})` → KeyError (question 누락) | PASS |
| 04 | `invoke` 실제 수량 → 8개, 호출 0 | PASS |
| 05 | dict → ChatPromptValue → AIMessage → TextAccessor / `isinstance(x, str)` True / `str(x)` 8개 | PASS |
| 06 | `invoke` 필요 수량 → 10개 | PASS |
| 07 | compare: (8개,8개) (10개,10개) (보류,보류) 모두 동일 | PASS |
| 08 | 정상: `{"answer":"8개","sources":["FALL-01"],"abstained":false}` / 날씨: `{"answer":"근거 부족으로 보류","sources":[],"abstained":true}` | PASS |
| 09 | invalid → VALIDATION_REJECTED / A 수용·일치 True / B 거부(sources missing, abstained bool_type) / C 수용·일치 False | PASS |
| 10 | adapter: 두 가상 모델 모두 8개 (공개 저장소 버전 출력 형식) | PASS |
| B1 | offline: 8개+FALL-01 / UNKNOWN_SOURCE_REJECTED / 빈 근거 보류, 모델 호출·DB 쓰기 0 | PASS |
| B2 | live 1회: 스키마·출처 통과, 답 "안전대 실제 수량은 8개입니다." → 정확 문자열 비교 False (형식 통과 ≠ 정답 일치) | PASS(형식) |
| 11 | batch: ['8개', '10개', '근거 부족으로 보류'] 순서 보존 | PASS |
| 12 | async 3건 동일 / stream '8', '개' 2조각 (합성 조각, 실제 토큰 아님) | PASS |
| B3 | measure: invoke 17.1ms / batch 3.2ms / async 3.6ms / stream 첫 조각 0.52ms·전체 0.54ms, 모두 match True (합성 지연 없음, 1회 측정) | PASS |
| 13 | `unittest test_lesson17_lab test_lesson17_extension` → 12 tests OK (공개 저장소 버전) | PASS |
| B4 | trace: `ch02-synthetic-lcel` Run success, prompt→mock_model→parser 노드 확인, 모델 호출 0 | PASS |
| 14 | StarterKit `pytest -q tests` 350 passed / 로컬 MOCK health ok, 법령→regulation·예방→prevention, sources 0 / Vercel 배포본 동일 결과, 최신 커밋 배포 success | PASS |
| B5 | `ch02-lcel-integration`: 답변 단계 LCEL 체인화 + citation_check + 계정 HOLD, 새 테스트 10개 PASS | PASS |
| B6 | pytest 360 passed / LIVE 1회 200, 입력 토큰 1,381 동일, citation valid / 2번째 429 | PASS |
| LIVE / Preview | Preview(MOCK) PASS / LIVE: B2 1회 + B6 1회 (개인 키) | PASS |

- STEP 14 참고: `check_preview.ps1`은 BOM 없는 UTF-8이라 Windows PowerShell 5.1에서 그대로 실행하면 '법령'이 깨져 prevention으로 분기된다. `& ([scriptblock]::Create((Get-Content .\check_preview.ps1 -Raw -Encoding UTF8))) -Local`로 실행하면 정상.
- 모델 API 호출 수: LLM 2 + 임베딩 1 / DB 쓰기: 0 / Trace 전송: 합성 Run 1
- 비밀키·실제 문서 원문은 기록하지 않았다.

[Chapter 01 학생 평가 양식](../chapter01/baseline_evaluation.md)
