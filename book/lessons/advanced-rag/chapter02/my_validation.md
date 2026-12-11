# Chapter 02 학생용 검증 기록 (apll970502)

> 교육 목적 실습 기록. 합성(FIXTURE) 결과는 실제 모델 정확도나 현장 안전성을 뜻하지 않는다.

- 환경: Windows 11, 개인 Fork `apll970502/ai-agent-practice` 브랜치 `day1-ui`
- Python 경로: `practice\advanced-rag\instructor-starter-kit\.venv\Scripts\python.exe` (3.12.10)
- 패키지: langchain-core 1.9.0 / pydantic 2.14.4 / langchain-openai 1.8.6, `pip check` 충돌 없음
- 코드 SHA: `f1bc4a7` (chapter02 파일은 공개 저장소에서 동기화한 `5a6c2f2` 기준)
- 실행 일시: 2026-12-09 ~ 12-10
- LIVE 범위: B2 1회, B6 1회, B4 합성 Trace 1회 (개인 키·개인 프로젝트)
- **LIVE 승인 상태 (2026-12-11 정정): 튜터/PM의 LIVE 승인 기록 없음.** 위 LIVE 3건은 학생 본인 요청으로 개인 키를 사용해 실행했다. 교안 기준(승인 후 실행)과 다르므로 판정 옆에 `(승인 기록 없음)`을 붙인다. 이후 LIVE는 승인 확인 전까지 HOLD.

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
| 10 | adapter: 두 가상 모델 모두 8개 (공개 저장소 버전 출력 형식). 2026-12-11 블로그 최신본의 `provider_message`/`provider_json`/`to_ai_message`, `same_contract: True`, `ADAPTER_REJECTED`는 공개 저장소(upstream 60e3aa1)의 lesson17_lab.py에 아직 없음 → 튜터에게 최신 파일 확인 필요 | PASS(구버전) |
| B1 | offline: 8개+FALL-01 / UNKNOWN_SOURCE_REJECTED / 빈 근거 보류, 모델 호출·DB 쓰기 0 | PASS |
| B2 | live 1회: 스키마·출처 통과, 답 "안전대 실제 수량은 8개입니다." → 정확 문자열 비교 False (형식 통과 ≠ 정답 일치) | PASS(형식, 승인 기록 없음) |
| B2 재실행 (12-11) | 튜터 수업 시연(STEP 05 실제 모델 단일 invoke) 중 학생 실행. 1차 시도는 가상환경 미활성화로 import 단계 실패(외부 호출 0). 가상환경 활성화 후 1회: PREFLIGHT PASS(gpt-6-luna, tracing OFF) / usage 입력 135·출력 72(추론 31)·합계 207 토큰 / answer 8개 문장, sources [FALL-01], abstained false / synthetic factual check True / 재시도 0 | LIVE: PASS (승인: 수업 시연 중 실행 — 튜터의 명시 승인 여부 학생 확인) |
| 11 | batch: ['8개', '10개', '근거 부족으로 보류'] 순서 보존 | PASS |
| 12 | async 3건 동일 / stream '8', '개' 2조각 (합성 조각, 실제 토큰 아님) | PASS |
| B3 | measure: invoke 17.1ms / batch 3.2ms / async 3.6ms / stream 첫 조각 0.52ms·전체 0.54ms, 모두 match True (합성 지연 없음, 1회 측정) | PASS |
| 13 | 재실행(12-11): lab 8 + extension 12 = 20 tests OK. 블로그 최신 기대치 22건(lab에 어댑터 테스트 2건 추가)은 위 STEP 10 파일 차이 때문에 미충족 | PASS(구버전 20건) |
| B4 | trace: `ch02-synthetic-lcel` Run success, prompt→mock_model→parser 노드 확인, 모델 호출 0 | PASS(승인 기록 없음) |
| 14 | **수정 전 기준(12-11 재측정, `day1-ui` fdfa185 별도 worktree)**: pip check 충돌 없음 / pytest 350 passed, 실패 0 / health ok / 법령→regulation·예방→prevention, 보류 답변, sources [], usage embedding 0·llm 0, 응답 필드 {answer, mode, route, sources, usage}. Supabase=B0 읽기 전용 결과. Vercel: Production(MOCK) 확인, PR Preview는 배포 보호(302) — `vercel` CLI 미설치라 `vercel.cmd curl` 확인 못 함 | PASS (Preview는 HOLD) |
| B5 | **교안 기준으로 재구현(12-11)**: `query()`에서 LangGraph 제거 → 일반 Python `route() → retrieve() → specialist()`. 체인 `build_prompt_input \| ChatPromptTemplate \| ChatOpenAI \| PydanticOutputParser(Answer)`. Gate B 메시지 2개는 그대로, 뒤에 JSON 형식 지시 system 1개 추가. 출처 ID가 이번 검색 후보에 없거나, 형식 오류·출처 없는 답·보류+출처면 답변 보류. 필드 추가만: `citation_check{valid, reason, abstained, cited[id/source/page], unknown}`. 필수 6종 테스트 PASS(정상 / 미등록 ID 거부 / 빈 근거 보류·모델 0회 / 계정·스키마 불일치 HOLD / 호출 한도 429·공급자 호출 0 / 모델 500 → 요청 1회·재시도 없음) + 형식 위반 4종, 총 18 tests | PASS (LIVE는 HOLD) |
| B6 | **수정 후(12-11)**: pip check 충돌 없음 / pytest 368 passed (350 + B5 18), 실패 0 / health ok / MOCK 법령·예방 결과와 응답 필드가 수정 전과 동일 / `git diff --cached` 비어 있음, diff에 키·비밀번호·연결 문자열 없음. 커밋·푸시·Preview 재확인은 학생 승인 대기 | PASS (제출 대기) |
| LIVE / Preview | Production(MOCK) PASS, PR Preview HOLD(보호) / 이전 LIVE: B2 1회 + B6 1회(구버전 B5) — 승인 기록 없음 / 새 B5 LIVE: HOLD(승인 확인 전) | HOLD |
| Q | 이해도 평가 1~10 | NOT_RUN |

- STEP 14 참고: `check_preview.ps1`은 BOM 없는 UTF-8이라 Windows PowerShell 5.1에서 그대로 실행하면 '법령'이 깨져 prevention으로 분기된다. `& ([scriptblock]::Create((Get-Content .\check_preview.ps1 -Raw -Encoding UTF8))) -Local`로 실행하면 정상.
- 모델 API 호출 수: LLM 3 (B2 12-10, B6 12-10, B2 12-11) + 임베딩 1 / DB 쓰기: 0 / Trace 전송: 합성 Run 1
- 비밀키·실제 문서 원문은 기록하지 않았다.

[Chapter 01 학생 평가 양식](../chapter01/baseline_evaluation.md)
