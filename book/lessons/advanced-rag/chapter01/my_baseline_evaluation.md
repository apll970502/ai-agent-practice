# Day 1 학생용 기준선 평가 기록 (apll970502)

> 교육 목적 실습 기록. MOCK은 API 계약·안전한 보류 확인, Fixture는 합성 데이터 규칙 검색이며 실제 RAG 정확도가 아니다. LIVE는 별도 표에 분리했다. 상세 근거는 `practice/advanced-rag/instructor-starter-kit/PORTFOLIO.md`.

| 메타데이터 | 기록 |
|---|---|
| 코드 SHA / 실행 일시 / 환경 | 기준 `3b90f86`(공개 원본) → 개인 `day1-ui` `f1bc4a7` / 2026-12-08~10 / Windows 11, Python 3.12.10 |
| 평가셋 버전 / 해시 | Fixture `fixture-v1` (`fixture_rag.py` SHA256 앞 12자리 `28f7c703bdf2`) |
| 모드 / 모델 / 데이터 버전 / Top-K | Fixture 규칙 검색 / 모델 없음 / fixture-v1 / 3 |
| 외부 호출 및 비용 승인 | MOCK·Fixture 외부 호출 0. LIVE는 개인 OpenAI 키로 최소 요청만 실행(아래 별도 표) |

## MOCK 변경 전후 비교

변경 = 제목 `My Safety AI Assistant`, 배경색, 검색 후보 근거 UI 추가 (`src.jsx`, 커밋 `e24dfb7`).

| ID | 입력 | 변경 전 실제 결과 | 변경 후 실제 결과 | HTTP / route / sources | 판정 |
|---|---|---|---|---|---|
| M01 | 법령 | 200, MOCK, 보류 답변 | 200, MOCK, 보류 답변 (로컬·Vercel 동일) | 200 / regulation / [] | PASS |
| M02 | 예방 | 200, MOCK, 보류 답변 | 200, MOCK, 보류 답변 (로컬·Vercel 동일) | 200 / prevention / [] | PASS |
| M03 | 빈 질문 (터미널) | 422 | 422 (빈 문자열 string_too_short, 공백 visible characters) | 422 / — / — | PASS |
| M04 | 승인 없는 LIVE 요청 | 403 | 403 "Live disabled or unauthorized" | 403 / — / — | PASS |

## Fixture 평가 (`fixture_rag.py --evaluate`, model_api_calls 0)

| ID | 실제 답변 / 근거 | Hit@K | 근거 커버리지 | 답변 정확도 | 보류 적절성 | 판정 |
|---|---|---|---|---|---|---|
| Q01 | 실제 수량 8개 / FALL-01, FALL-02 | 1/1 | 1.0 | 정답 | 해당 없음(답변) | PASS |
| Q02 | 필요 수량 10개 / FALL-02, FALL-01 | 1/1 | 1.0 | 정답 | 해당 없음(답변) | PASS |
| Q03 | 실제 수량 8개; 관리 절차 기록 확인 / FALL-01, FALL-02, MGMT-01 | 1/1 | 1.0 (2/2) | 정답 | 해당 없음(답변) | PASS |
| Q04 | 근거 부족으로 보류 / 후보 없음 | 해당 없음 | 해당 없음 | 정답(보류) | 적절 | PASS |
| Q05 | 근거 부족으로 보류 / 후보 FALL-01, FALL-02 (모호한 질문) | 해당 없음 | 해당 없음 | 정답(보류) | 적절 | PASS |

요약: 답변 가능 3문항 Hit@3 3/3, 근거 커버리지 4/4 필수 근거, 답변 정확도 5/5, 보류 적절성 2/2. 합성 데이터 결과이며 실제 문서 성능이 아니다.

## LIVE 실제 문서 기준선 (Fixture와 별도)

| 실행 조건 | 실제 기록 |
|---|---|
| 코드 SHA / 데이터 목록 버전·해시 / 개발셋 버전·해시 | `day1-ui` `1795be0`+personal_db / `안전대_웹용.pdf` SHA256 `d0b34baa…6bd83b` (공통 매니페스트 D18) / 강사 개발셋 미공개 → 자체 4문항 |
| 모델 / 임베딩 / Top-K | gpt-6-luna / text-embedding-3-small / 4 |
| 실제 적재 문서·청크 수 / 실행 일시 | 1개 문서 · 3청크(1~3쪽) / 2026-12-09 |
| 예산 / 요청 상한 / 실제 요청 및 실패 횟수 | 개인 키 최소 사용 / LIVE_MAX_REQUESTS 2~10 / 질문 LIVE 4회(+Trace 2회, React UI 1회), 실패 0 |
| LangSmith 프로젝트·Trace ID (비공개 증거) | `ax2_apll970502-chapter01`, ID는 비공개 보관 |
| 계획 문항 수 / 실행 수 / 미실행 수 | 자체 4 / 4 / 0 (강사 개발셋 30문항은 NOT_RUN) |

| 질문 ID | 기대 근거 문서·페이지 | 검색 후보 문서·페이지 | Hit@4 | 근거 커버리지 | 답변 정확도 | 근거 충실도 | 보류 적절성 | 지연·호출·비용 | 판정 |
|---|---|---|---|---|---|---|---|---|---|
| DEV-L01 착용 전 점검사항 | D18 3쪽 | 3, 1, 2쪽 | 1/1 | 1/1 | 정답 | 3쪽 점검표와 일치(수동 대조) | 해당 없음 | 11.4s · emb1/LLM1 · 1381/410 tok | PASS |
| DEV-L02 연결장치 톤수 | D18 2쪽 | 1, 2, 3쪽 | 1/1 | 1/1 | 정답(2.2톤) | 2쪽 일치 | 해당 없음 | 8.0s · emb1/LLM1 · 1388/95 tok | PASS |
| DEV-L03 고정점·연결장치 복합 | D18 1·2쪽 | 2, 1, 3쪽 | 1/1 | 2/2 | 정답 | 1·2쪽 일치, 현행 법령 확정 불가 명시 | 해당 없음 | 8.2s · emb1/LLM1 · 1383/732 tok | PASS |
| DEV-L04 서울 날씨(무관) | 없음 | 3, 1, 2쪽 (유사도 0.04~0.10) | 해당 없음 | 해당 없음 | 정답(보류) | — | 적절 | 6.4s · emb1/LLM1 · 1376/223 tok | PASS |

한계: 문서 1개·3청크라 Top-4가 사실상 전체 문서이므로 Hit@4는 변별력이 없다. 자체 4문항 결과를 전체 30문항 성능으로 보고하지 않는다. 비용은 provider 콘솔 기준 미집계(토큰만 기록). 공통 문서는 18/20 검증 완료(D04·D16 미확보), 미적재.

## 학생 개발·배포 증거

| 항목 | 증거 | 상태 |
|---|---|---|
| 검색 후보 UI 직접 구현 / 기존 계약 보존 | `src.jsx` 근거 섹션, MOCK 빈 목록 문구·LIVE 3·1·2쪽 표시, API 계약 동일 | PASS |
| PORTFOLIO.md / 개인 PR / 커밋 SHA | PORTFOLIO.md 누적 기록 / `apll970502/ai-agent-practice` PR #1 / `f1bc4a7` | PASS |
| pytest / npm build | `pytest -q tests` 350 passed / `npm.cmd run build` 성공 | PASS |
| Vercel Preview Ready / SHA / health / MOCK | 최신 커밋 배포 success, health ok, 법령→regulation·예방→prevention | PASS |
| LIVE UI / 실제 LangSmith 자동 Trace | React LIVE 200·근거 표시 / LangGraph 자동 Trace 2건 확인 | PASS |
