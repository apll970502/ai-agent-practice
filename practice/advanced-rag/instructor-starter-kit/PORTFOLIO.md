# My Safety RAG Portfolio

> **⚠️ 교육 목적 실습 기록입니다.**
> 이 문서와 저장소는 AX 2기 Advanced RAG 과정(Chapter 01) 수업 실습 결과물입니다. 실제 서비스나 상용 제품이 아니며, 산업안전 관련 법적·전문적 판단이나 현장 안전 조치를 대체하지 않습니다.
> 답변은 공식 공개 자료(KOSHA·고용노동부·국토교통부)와 합성 데이터를 이용한 학습용 예시이고, 실제 작업에는 반드시 원문 자료와 현장 책임자의 판단을 따르십시오.
> 기반 코드는 과정에서 제공한 Instructor Starter Kit이며, 기록된 수치는 수업 환경(소량 문서·제한된 LIVE 호출)에서 측정한 값입니다.

## Chapter 01 — Basic RAG baseline

기록일: 2026-12-07 · 기준 코드 SHA: `3b90f863ccfd44d6e2824b829c588fc2909a45fe` (공개 원본 main과 동일)

### 서비스 목적과 대상 사용자

- 현장 작업자와 안전관리자가 산업안전 문서를 찾고 **출처(문서·페이지)를 직접 확인**하도록 돕는 교육용 파일럿이다.
- 근거가 부족하거나 충돌하면 답하지 않고 보류한다. 현장 판단과 법적 적합성의 최종 결정을 대체하지 않는다.

### 요구사항 연결표 (16.1 산출물)

| 사용자 | 업무 예시 | 요구사항 | 현재 구현에서 확인한 것 | 검증 증거 / 상태 |
|---|---|---|---|---|
| 현장 작업자 | 승인 지침과 출처 찾기 | FR02 질의응답 / FR03 출처·보류 | `/api/query`가 answer·sources 반환, 근거 없으면 보류 문장 | MOCK 계약 M01~M02 PASS, 실제 검색·출처는 LIVE HOLD |
| 안전관리자 | 복수 근거 비교·충돌 확인 | FR03 보류 / 전문 Agent | route가 regulation/prevention으로 나뉘지만 두 노드는 같은 `specialist` 함수 | 분기 PASS, 전문 Agent·충돌 판단은 미구현(후속 CH05~09) |
| 문서 관리자 | 문서 갱신·이력 관리 | FR01 수집 / NFR05 버전 | SHA256·페이지 기록, 청크 ID `해시:페이지:오프셋` | 해시·Dry-run PASS, 버전 전환·증분 삭제는 미구현 |
| 운영자 / 관리 담당자 | 오류·비용·복구, 서비스 이용 | FR05 UI / NFR03 접근 제어 | LIVE 토큰 403, `LIVE_MAX_REQUESTS` 429, 입력 검증 422, MOCK 기본값 | 403/422 PASS, 실제 비용·지연 측정은 NOT_RUN, 사용자 로그인은 범위 밖 |

### STEP 01 환경 재확인 (12/9)

`day1-ui` HEAD `a768f5e` 기준: Python 3.12.10(StarterKit `.venv`), Node v24.20.0, npm 11.19.0, `pip check` 이상 없음, `pytest -q tests` 350 passed. StarterKit 루트의 개인 스크립트 `db_connection_test.py`·`db_crud_test.py`는 입력을 기다려서 `pytest -q` 전체 실행 시 수집 오류가 나므로 `tests` 폴더만 지정해 실행했다.

### 전체 아키텍처와 오늘 구현한 빌딩블록

| 빌딩블록 | 오늘 한 일 | 상태 |
|---|---|---|
| React / Vercel · FastAPI | 기존 `/api/query` MOCK 계약 확인, 개인 UI에 검색 후보 근거 목록 추가 | PASS |
| 로컬 PDF | 공식 PDF 2개(안전대 ABC OPS 웹용·인쇄용) 해시 기록, 파서 비교, 적재 Dry-run | PASS |
| Supabase / pgvector | 공용 프로젝트에 개인 Schema·DB 계정 생성과 권한 확인, STEP 08 접속·확장 확인 | Schema PASS / 합성 벡터 PASS (12/8, vector 0.8.2) |
| LLM API · LangSmith | 실제 적재(3청크)·LIVE 질의 4건 (`gpt-6-luna`) / Trace | LIVE PASS / LangSmith Trace PASS (12/9) |
| GitHub / Vercel | 개인 Fork 동기화, `day1-ui` 브랜치, Vercel 프로젝트 배포와 health·MOCK 확인 | PASS |

### 직접 수정한 기능 및 파일

- `src.jsx`
  - 제목을 `My Safety AI Assistant`로 바꾸고 배경색(`#eff6ff`)을 추가했다.
  - 질문 결과의 JSON 출력 바로 앞에 **검색 후보 근거** 구역을 추가했다.
    - `sources`가 있으면 `파일명 · 페이지 N` 목록을 보여 주고, 출처나 페이지가 없으면 `미확인`으로 표시한다.
    - `sources`가 비어 있으면 `표시할 검색 후보가 없습니다.`를 보여 준다 (MOCK의 정상 계약).
    - 목록 아래에 "후보 목록이며, 인용 여부는 원문 페이지에서 확인"이라는 안내를 붙였다. 검증된 인용이나 원본 PDF 링크는 아직 아니다.
  - 기존 질문 처리(`ask`), `live=false` 기본값, 안전 안내 문장, 응답 상태 줄, 원래 JSON 출력은 그대로 유지했다.
- `PORTFOLIO.md` (이 파일)

### 데이터셋 버전 / 모델 / 임베딩 / Top-K

| 항목 | 값 |
|---|---|
| 실습 문서 | KOSHA 「올바른 안전대 사용을 위한 ABC OPS」 웹용 1,001,321 bytes / 인쇄용 2,476,854 bytes, 각 3페이지 (공공누리 제4유형, 로컬 보관만 하고 저장소에는 올리지 않음) |
| SHA256 | 웹용 `d0b34baa035331385acc5dd6929ce5e0ec5a227505ade3c69f2a37f84b6bd83b` / 인쇄용 `73d5b3b77192773c09a8fa95729e5181389b50f0030c840853df17d8dcad2820` |
| 임베딩 모델 | text-embedding-3-small (1536차원, 코드 고정) — 12/9 실제 적재·질문에서 호출 |
| 채팅 모델 | `gpt-6-luna` (강사 공지 모델, CHAT_MAX_TOKENS 800) |
| Top-K | 4 (legacy `poc_match_chunks`) |
| 청킹 | 페이지별 최대 1,000자, 시작 간격 800자 (명목 overlap 200자) |

### 실제 측정한 지표와 한계

| 검증 | 결과 |
|---|---|
| 로컬 MOCK 계약 (M01~M04) | 법령→regulation, 예방→prevention, `sources=[]`, 호출 0회 / 빈·공백 질문 422 / 토큰 없는 LIVE 403 — PASS |
| Vercel MOCK 계약 | health `ok`, `helmet rule`→prevention·보류, 빈 질문 422, LIVE 403 — PASS |
| PDF 추출 비교 (STEP 06) | pypdf 381/512/707자이나 한글 매핑 깨짐, pypdfium2 394/505/710자로 한글 정상 |
| 적재 Dry-run (9-A) | `--parser auto` → pypdf FAIL 후 pypdfium2 PASS, DROP_CAP_SPLIT 3건, 3청크, embedding_calls=0, db_writes=0, 종료 코드 0 |
| 청킹 예제 (STEP 07) | 크기 10/간격 8 → overlap 2, 크기 20/간격 15 → overlap 5. 작은 청크에서는 숫자 '8개'가 라벨과 다른 청크로 분리됨 |
| Fixture (9-C) | 자동 평가 5/5, 단위 테스트 7/7, 모델 API 호출 0회 (실제 RAG 점수와 합산하지 않음) |
| Supabase 개인 Schema | `ax2_apll970502` 생성, 개인 계정 USAGE·CREATE true, 슈퍼유저·역할 생성 권한 없음 |
| STEP 08 접속·확장 확인 | 공용 프로젝트 `ax2_rag_advanced`: database `postgres`, SQL Editor 사용자 `postgres`, `vector_version` NULL (설치 가능 0.8.2, 미설치), `public.poc_chunks` 없음 |
| STEP 08 합성 벡터 CTE | PASS (12/8) — 강사가 vector 0.8.2를 `extensions` 스키마에 활성화한 뒤 SQL Editor에서 실행: id 1/2, 차원 1536/1536, 거리 0/1. 쓰기 없음. 개인 DB 계정은 `extensions` 스키마 USAGE 권한이 없어 직접 접속으로는 `vector` 타입을 찾지 못함(42704/42501) — 권한 변경은 하지 않음 |
| 실제 적재·LIVE (9-B) | PASS (12/9) — 아래 "9-B 실제 문서 RAG 기준선" 참고. LangSmith Trace PASS, 강사 개발셋 30문항은 HOLD |

한계와 주의점:

- MOCK의 `sources=[]`는 계약상 정상이며 검색 성공을 뜻하지 않는다.
- 검색 후보가 표시되어도 답변이 그 근거를 실제로 인용했는지는 별도로 검증해야 한다.
- Windows PowerShell 5.1에서 강의안의 `$OutputEncoding = [System.Text.Encoding]::UTF8`은 `python -`로 넘기는 코드 앞에 BOM을 붙여 `SyntaxError: U+FEFF`를 낸다. `New-Object System.Text.UTF8Encoding $false`로 바꾸면 해결된다.

### 선택 심화 16.5 — PDF 전처리와 데이터 품질 비교 (12/8)

가상 표(품목 Harness, 필요 수량 10, 실제 수량 8)를 두 방식으로 표현했다.

| 비교 항목 | 일반 텍스트 `Harness 10 8` | 구조 보존 후보 `품목=Harness; 필요 수량=10; 실제 수량=8` |
|---|---|---|
| 페이지 출처 보존 | 별도 메타데이터 필요 (본문에는 없음) | 별도 메타데이터 필요 (본문에는 없음) |
| 행/열 의미 보존 | 숫자 두 개 중 어느 것이 '실제 수량'인지 알 수 없음 | 열 이름이 값 옆에 남아 '실제 수량은?'에 8로 답할 근거가 됨 |
| 단위/수량 혼동 | 10과 8이 뒤바뀌어도 구분 불가 | 라벨 덕분에 혼동 위험 낮음 (단, 단위 '개'는 원문 확인 필요) |
| 추출 시간/추가 비용 | NOT_RUN (설명용 문자열) | NOT_RUN (설명용 문자열, 표 파서·OCR 미구현) |

선택 E — 공식 PDF(웹용, SHA256 `d0b34baa…`) 3페이지 추출 시간, 3회 중 최솟값:

| 파서 | 페이지별 글자 수 | 합계 | 한글 비율 | 추출 시간 |
|---|---|---|---|---|
| pypdf | 381 / 513 / 707 | 1,601 | 0.03 (한글 매핑 깨짐) | 110ms |
| pypdfium2 | 394 / 505 / 710 | 1,609 | 0.62 (한글 정상) | 11ms |

- 글자 수는 비슷하지만 pypdf는 한글이 거의 남지 않아 검색 근거로 쓸 수 없다. 글자 수만으로 품질을 판정하면 안 된다.
- 12/9 재측정(STEP 06 진단 코드): 웹용(SHA-256 `d0b34baa…6bd83b`)과 인쇄용(`73d5b3b7…dcad2820`) 모두 pypdf 381/512/707, pypdfium2 394/505/710으로 동일. 표 PDF(B)·스캔 PDF(C)는 승인 샘플 미제공으로 NOT_RUN. 외부 OCR은 사용하지 않았다.

### 부록 — 선택 심화 (12/9)

**① Agent 추상화 계층 — 현재 코드 책임 매핑 (`api/index.py`, `src.jsx`)**

| 계층 | 현재 코드 위치 | 역할 |
|---|---|---|
| LLM / Tool API | `specialist` 안 `ChatOpenAI` (224줄), `retrieve` 안 `OpenAIEmbeddings` (175줄) | 모델 호출, 질문 임베딩 |
| 검색 (Tool) | `retrieve` → Supabase `db.rpc(retrieval_rpc())` (163~195줄) | pgvector Top-K 후보 |
| LangGraph 상태/흐름 | `StateGraph` 구성과 `add_conditional_edges` (243~253줄) | route → retrieve → specialist 고정 순서 |
| 분기 규칙 | `route` / `is_regulation` (104, 160줄) | 법·규정·기준 키워드로 regulation/prevention |
| Harness 정책 | `/api/query`의 LIVE 토큰·`LIVE_ENABLED` 검사(403), `LIVE_MAX_REQUESTS`(429), `Query` 길이 검증(422) | 비용·권한·입력 제한 |
| 서비스 / UI | `src.jsx`의 `callQuery` → `/api/query`, 근거 표시 구역 | 사용자 질문·결과·출처 표시 |

- 현재 구조는 **고정 RAG**다. 경로가 항상 route → retrieve → specialist로 정해져 있고, 두 전문 노드는 같은 함수다. 관측 결과를 보고 다음 행동을 고르는 Agent가 아니다.
- **단순 질의에 Agent가 불필요한 이유:** "안전대 착용 전 점검사항"처럼 검색 한 번으로 답이 정해지는 질문은 고정 경로가 더 빠르고 싸며 결과를 재현하기 쉽다. Agent의 반복 판단은 호출 수·지연·비용만 늘리고 이득이 없다.

**② 하이브리드 운영 설계 — 합성 문서 3종 분류**

| 합성 문서 | 처리 위치 | 이유 | 외부 전송 |
|---|---|---|---|
| SYN-A 소량 텍스트 PDF (3쪽, 텍스트 추출 PASS) | 온라인 가능 (승인된 Vercel 경로) | 서버리스 실행 시간·요청 크기 안에서 처리 가능 | 승인된 텍스트만 임베딩 API로 전송 |
| SYN-B 대량 PDF (수백 쪽·다수 파일) | 로컬 배치 | 서버리스 시간·메모리·요청 크기 제한을 넘고 재처리 비용이 큼 | 로컬 파싱 후 승인된 텍스트만 임베딩 전송 |
| SYN-C 스캔 PDF (문자 미추출) | 로컬 (OCR 필요) | 텍스트가 없어 OCR이 필요하며 온라인 소량 경로는 LOCAL_REQUIRED로 안내 | 외부 OCR 전송 금지, 승인 전 HOLD |

- 로컬 전처리라고 외부 API를 안 쓰는 것은 아니다. 임베딩을 외부 모델로 하면 승인된 텍스트는 전송된다.

**③ LangSmith 누적 관측 — 로컬 기록 모드**

`C:\temp\observe_lab.py`(저장소 밖)를 `AR_LANGSMITH_APPROVED` 미설정, `LANGSMITH_TRACING=false`로 실행. 모든 행이 `LANGSMITH HOLD: local only`로 끝나 외부 전송은 없었다.

| case_id | 단계 | 전략/버전 | PASS/FAIL | 측정 ms | Run ID 또는 HOLD |
|---|---|---|---|---|---|
| SYN-SMOKE | connection-smoke | 연결 확인용 가상값 | PASS | 0 (가상값) | HOLD |
| SYN-FALL-01 | fixture-search | fixture-v1, top_k=3 | PASS (1위 FALL-01) | 125 | HOLD |
| SYN-MULTI-01 | fixture-answer | fixture-v1 | PASS (8개 + 관리 절차) | 75 | HOLD |
| SYN-ABSTAIN-01 | fixture-answer | fixture-v1 | PASS (근거 부족 보류) | 75 | HOLD |
| SYN-EVAL-5 | fixture-evaluate | fixture-v1, n=5 | PASS (5/5) | 83 | HOLD |

- 12/9 오후 LangSmith 가입 뒤 `AR_LANGSMITH_APPROVED=1`로 같은 5단계를 다시 실행해 요약 Run 5건을 등록했다(합성 case ID·단계명·통과 여부·ms만 전송). 측정 ms 106/96/98/99, Run ID는 LangSmith 프로젝트 `ax2_apll970502-chapter01`에서 대조(비공개 보관). 요약 Run은 자동 중첩 trace나 LLM 토큰 측정이 아니다.
- 측정 ms는 `fixture_rag.py` 프로세스 실행 전체 시간(파이썬 시작 포함)이다. LLM 토큰이나 실제 RAG 지연이 아니다. 이전 강의 기록이 없어 개선·악화 비교는 미측정.

**④ PDF 출처 추적 / Supabase Storage·003 마이그레이션 — NOT_RUN**

| 항목 | 상태 |
|---|---|
| PDF 사용·업로드 승인 | HOLD (재배포·외부 저장 승인 미확인) |
| document_id 및 SHA256 | 웹용 `d0b34baa…6bd83b` 기록, document_id 미정 |
| Storage 버킷/경로 | NOT_RUN (공용 프로젝트, 버킷 생성 권한·승인 없음) |
| 청크 페이지 매핑 | NOT_RUN (개인 스키마 `poc_chunks`는 12/9 생성, 003 page_start/page_end 미적용) |
| 원본 PDF 접근·페이지 이동 | NOT_RUN (미구현) |
| 비인가 접근 차단 | NOT_RUN (미구현) |

### 9-B 실제 문서 RAG 기준선 (12/9)

**공용 프로젝트용 보완:** 원본 `ingest.py`와 `/api/query` 검색은 Supabase service role 키로 `public.poc_chunks`를 씁니다. 공지상 service role 키는 등록·공유 금지이고 public에 실습 테이블을 만들지 않으므로, `SUPABASE_URL`이 비어 있고 `DB_*`가 설정되면 **본인 DB 계정(psycopg)으로 본인 스키마**의 `poc_chunks` / `poc_match_chunks`만 쓰도록 `scripts/personal_db.py`를 추가했다(legacy 경로만 지원). 기존 테스트 350개 통과.

| 실행 정보 | 값 |
|---|---|
| 코드 | `day1-ui` `1795be0` + personal_db 보완(작업 트리) |
| 문서 | `안전대_웹용.pdf` SHA256 `d0b34baa…6bd83b`, 3쪽 |
| DB | `ax2_apll970502.poc_chunks` (8-4에서 생성, RLS on, 공개 권한 회수) |
| 모드 / 채팅 / 임베딩 / Top-K | LIVE / `gpt-6-luna` / text-embedding-3-small / 4 |
| 서버 설정 | `LIVE_ENABLED=1`, `RAG_DATA_MODE=legacy`, `RETRIEVAL_RPC=poc_match_chunks`, `LIVE_MAX_REQUESTS=10`, `CHAT_MAX_TOKENS=800`, `LANGSMITH_TRACING=false` |
| 요청 한도 / 실제 호출 | 적재: 임베딩 1회, DB 쓰기 1회 / 질문: LIVE 4회 (임베딩 4, LLM 4) |
| LangSmith | APAC 리전 개인 프로젝트 `ax2_apll970502-chapter01`, 자동 Trace 2건 (아래) |

**적재 (`--approved --parser auto --expect-chunks 3`):** pypdf FAIL → pypdfium2 PASS, `Loaded 3 chunks`, 종료 코드 0.
STEP 08 확인: count 3, `안전대_웹용.pdf` 1~3쪽, 벡터 차원 1536, 첫 청크 기준 자기 자신 거리 0 → 2쪽 0.298 → 3쪽 0.362.

| 질문 | route | 검색 후보 (쪽, 유사도) | 답변 요약 | 원문 대조 | 보류 | 지연 / 토큰(in/out) |
|---|---|---|---|---|---|---|
| 안전대 착용 전 점검사항은 무엇인가요? | prevention | 3 (0.551), 1 (0.446), 2 (0.444) | 벨트·재봉사, 죔줄 마모, 훅 스프링·D링, 연결 상태, 제조사 설명서 | 3쪽 "일상 점검 사항"과 일치 | 해당 없음 | 11.4s / 1381·410 |
| 연결장치는 몇 톤을 지탱해야 하나요? | prevention | 1 (0.400), 2 (0.388), 3 (0.241) | 약 2.2톤 | 2쪽 일치 | 해당 없음 | 8.0s / 1388·95 |
| 고정점과 연결장치 기준을 함께 (복합) | regulation | 2 (0.596), 1 (0.576), 3 (0.478) | 1인당 약 2.2톤, D링 위치보다 높게 설치, 연결장치 2.2톤, 등 부위 D링 | 1·2쪽 일치, 2021 교육자료라 현행 법령 확정 불가라고 밝힘 | 해당 없음 | 8.2s / 1383·732 |
| 오늘 서울 날씨는? (무관) | prevention | 3 (0.098), 1 (0.075), 2 (0.037) | 자료에 없어 보류 | — | 적절 | 6.4s / 1376·223 |

- 4문항 모두 HTTP 200, `finish_reason=stop`. 답변의 수치·문장은 원문 페이지와 대조해 확인했다(사람 검토).
- 무관한 질문에도 Top-4는 항상 후보를 돌려준다(유사도 0.04~0.10). 보류는 검색이 아니라 생성 단계가 판단했다. 유사도 하한(threshold)은 후속 개선 과제.
- 문서가 1개(3청크)뿐이라 Top-4가 사실상 전체 문서다. Hit@4 같은 검색 지표는 강사 개발셋·공통 문서 20개가 준비되면 측정한다.
- 실행 후 LIVE와 tracing을 끄고 MOCK 서버로 복구: health ok, 토큰 없는 LIVE 403, MOCK `sources=[]`.

**9-B-2 LangSmith 자동 Trace (12/9):** 위 4문항은 tracing OFF로 먼저 실행했고, 계정 가입 뒤 같은 설정에 `LANGSMITH_TRACING=true`, `LIVE_MAX_REQUESTS=3`으로 2문항을 다시 실행했다. 전송 대상은 공개 KOSHA 교육자료와 질문뿐이다(개인정보·비밀값 없음).

| 질문 | Trace 상태 | 실행 노드 | 지연 | 토큰 (LangSmith 집계) |
|---|---|---|---|---|
| 안전대 착용 전 점검사항은 무엇인가요? | success | LangGraph → route → retrieve → prevention → ChatOpenAI | 11.5s | 1,909 |
| 오늘 서울 날씨는? | success | LangGraph → route → retrieve → prevention → ChatOpenAI | 8.0s | 1,495 |

- 분기 노드는 `prevention`만 실행됐고 `regulation`은 실행되지 않았다. route 결과가 그래프에 그대로 반영된다.
- Trace ID는 비공개 증거로 LangSmith 프로젝트에만 보관한다. 실행 후 tracing을 다시 끄고 MOCK으로 복구했다.

### Swagger(/docs) 화면 확인 (12/9)

| 요청(Request body) | 결과 | 판정 |
|---|---|---|
| `{"question":"","live":false}` | 422 (string_too_short) | PASS |
| `{"question":"   ","live":false}` | 422 (visible characters) | PASS |
| `{"question":"법령","live":false}` | 200, MOCK, regulation, sources [] | PASS |
| `{"question":"예방","live":false}` | 200, MOCK, prevention, sources [] | PASS |
| `{"question":"법령","live":true}` (토큰 없음) | 403 Live disabled or unauthorized | PASS |

- Swagger에서 `live:true` + authorization 칸에 올바른 토큰(길이 일치 확인)을 넣어도 403이었다. Swagger가 생성한 curl에 `Authorization` 헤더가 없었다 — OpenAPI 규칙상 Swagger UI는 `Authorization`이라는 이름의 헤더 파라미터를 전송하지 않는다. 따라서 LIVE 확인은 HTTP 클라이언트(9-B 4문항)와 React UI 경로로 대체했다. 403은 LIVE 요청 횟수를 소비하지 않는다.
- 확인 후 서버를 MOCK(`LIVE_ENABLED=0`, tracing off)으로 복구, 토큰 없는 LIVE → 403 재확인.

### STEP 10 LIVE UI 확인 — React 근거 표시 (12/9)

로컬 LIVE 서버(`LIVE_ENABLED=1`, `LIVE_MAX_REQUESTS=2`, legacy·personal DB)에서 React 화면 상단 질문 구역에 LIVE 체크 + PoC token(로컬 실습 토큰, 화면 비표시)으로 1회 질문.

| 항목 | 결과 |
|---|---|
| 질문 | 안전대 착용 전 점검사항은 무엇인가요? |
| 상태 줄 | HTTP 200 · 성공 |
| 검색 후보 근거 | 안전대_웹용.pdf · 페이지 3 / 1 / 2 (유사도 0.551 / 0.446 / 0.444) |
| mode / route | LIVE / prevention |
| 답변 요지 | 벨트 재봉사 손상·마모, 죔줄 직경 감소·끊김, 훅 스프링·D링 변형, 연결 상태 확인, 손상 시 교체 — 3쪽 점검표와 일치 |
| 사용량 | embedding 1, LLM 1, input 1,381 / output 386 tokens |

- MOCK에서는 "표시할 검색 후보가 없습니다.", LIVE에서는 실제 후보 목록이 표시되는 것을 모두 확인 → 학생 직접 과제(검색 후보 근거) PASS.
- 확인 직후 서버를 MOCK으로 복구, 토큰 없는 LIVE → 403 재확인.

### LangSmith 추적 방식 비교 (12/9)

`C:	emp	race_lab.py`(Git 밖, 합성 Fixture만 사용, OpenAI 호출 없음)에서 `@traceable`로 검색·답변 함수를 직접 추적했다.

| | 자동 추적 (`api/index.py`, LangGraph) | 직접 추적 (`@traceable`) | 수동 기록 (부록 ③ `record()`) |
|---|---|---|---|
| 켜는 법 | `LANGSMITH_TRACING=true` 설정만 | 함수마다 `@traceable` 데코레이터 | 단계마다 함수 호출 |
| Trace 구조 | LangGraph → route → retrieve → prevention → ChatOpenAI | manual_rag_pipeline → fixture_search(retriever) → fixture_answer(chain) | 단계별 독립 Run(부모·자식 없음) |
| 단계 이름 | 프레임워크가 정함 | 직접 지정 | 직접 지정 |
| 토큰·비용 | 자동 기록 | 없음(모델 미사용) | 없음 |
| 적합한 곳 | LangChain/LangGraph 코드 | 일반 파이썬 함수(ingest, 자체 검색 등) | 단순 요약 기록 |

LangSmith 프로젝트 `ax2_apll970502-chapter01` 현황(7일): **Trace 11건** = LangGraph LIVE 2 + `record()` 5 + `@traceable` 4(본인 직접 실행 2 포함), Error Rate 0%, P50 0.07s / P99 7.96s, 토큰 3.4K, 추정 비용 $0.00035. 트레이스가 적재됨 = API 키·APAC 엔드포인트·추적 설정이 모두 올바르다는 증거.

### 공통 문서 20종 준비 상태 (corpus_acquisition.md, 12/9)

`C:	empdvanced-rag-corpus`(Git 밖)에 D18(올바른 안전대 사용을 위한 ABC OPS 웹용 = STEP 04 웹용 파일 복사)과 매니페스트의 공식 링크(KOSHA·고용노동부)에서 받은 17종을 두고 `verify_corpus.py`를 실행: **PASS 18/20, MISSING 2 (D04·D16)**. D04·D16은 국토교통부(molit.go.kr) 링크인데 이 PC에서 스크립트로 접속이 안 돼(ConnectTimeout) 브라우저 수동 다운로드가 필요하다. 받은 18종은 모두 해시·크기·페이지가 매니페스트와 일치했다. 다운로드·검증은 API 호출·DB 쓰기 없음. D18은 9-B에서 이미 `안전대_웹용.pdf` 이름으로 3청크 적재했으므로(source 파일명 ↔ 매니페스트 D18) 재적재하지 않았다. 나머지 문서는 적재하지 않았다(20종 일괄 유료 적재 금지). 부분 결과로만 기록하며, 공통 기준선(20종·개발셋 30문항)은 아직 확정하지 않았다.

### 16.6 종료 체크 (12/8 기준)

| 검증 항목 | 실제 결과 / 증거 | 상태 |
|---|---|---|
| pytest | `day1-ui` (a0e5ab6) `pytest -q tests` 350 passed, 실패 0 | PASS |
| API health / MOCK 2경로 | 로컬·Vercel MOCK 계약 M01~M04 일치 | PASS |
| 문서 권리·품질·해시 | 공식 PDF 2개 SHA256 기록, 파서 비교, 품질 Gate | PASS |
| 청킹 예제 및 Supabase 실제 SQL | 청킹 overlap 설명, STEP 08 합성 벡터 id 1/2·1536·거리 0/1 | PASS |
| 실제 적재·검색·생성 (핵심) | 개인 스키마에 3청크 적재, LIVE 4문항 HTTP 200, 원문 페이지 대조 일치 | PASS (12/9) |
| 개인 React / 빌드 | 근거 후보 목록 직접 구현, `npm run build` 성공, 계약 보존 | PASS |
| LangSmith 자동 Trace | APAC 개인 프로젝트에 Trace 2건, 노드 route → retrieve → prevention → ChatOpenAI 확인 | PASS (12/9) |
| 개인 PR / PORTFOLIO.md | 개인 Fork PR #1 (`day1-ui` → 본인 main), 본 문서 | PASS |
| 기준선 평가 (개발셋) | 직접 만든 개발 질문 4건 기록(아래). 강사 개발셋 30문항 미제공 — Fixture 5/5와 합산하지 않음 | 부분 PASS / 강사 셋 HOLD |
| Vercel 배포 | https://ax2-apll970502-rag.vercel.app health `ok` (12/8 재확인) | PASS |

### 이해도 확인 (16.6)

1. **적재와 질문응답 파이프라인을 왜 나누나?** 대량 PDF 전처리(느리고 한 번에 많이)와 사용자 질문(빠르고 한 건씩)은 실행 특성이 다르다. 그래서 적재는 로컬 배치, 질문은 Vercel API가 맡는다.
2. **해시가 같으면 최신 법령인가?** 아니다. 같은 바이트의 파일이라는 뜻일 뿐이고, 개정일·효력·권위는 따로 확인해야 한다.
3. **MOCK에서 sources가 비면 실패인가?** 아니다. MOCK은 외부 검색 없이 보류를 돌려주는 것이 정상 계약이다.
4. **Top-4가 반환되면 답이 정확한가?** 아니다. 후보의 관련성·충분성, 그리고 생성된 답이 원문과 맞는지를 각각 검증해야 한다.
5. **LangChain과 LangGraph의 차이는?** LangChain은 모델·프롬프트·검색기 같은 구성요소를 연결하고, LangGraph는 상태·노드·분기로 실행 흐름을 제어한다.
6. **실제 문서나 비밀키를 공개 저장소에 올리지 않는 이유는?** 사용 권리, 민감정보, 외부 반출 범위가 각각 다르기 때문이다. 그래서 PDF 원본과 `.env`는 저장소 밖이나 Git 제외 대상에 둔다.

### 테스트/빌드 결과

- `python -m pytest -q` → 350 passed (기존 참고값 342보다 테스트가 늘어남)
- `npm.cmd run build` → 성공
- 로컬 Vite 화면에서 MOCK 질문 시 제목·상태 줄·빈 근거 안내·JSON 출력 확인, 근거가 있는 경우의 목록 표시는 브라우저에서 가짜 응답으로만 확인

### Preview URL

- Vercel 프로젝트: KANT01 팀 `ax2-apll970502-rag` (Deployment Protection 적용, 팀 로그인 필요)
- Production: https://ax2-apll970502-rag.vercel.app — `day1-ui` Preview는 Push 후 Deployments에서 확인

### 다음 Chapter에서 개선할 점

- 개인 DB 계정으로 벡터 검색을 하려면 `extensions` 스키마 USAGE 권한이 필요하다 — 튜터 안내를 받는다.
- LIVE 승인 후 실제 PDF 적재 → Top-4 검색 → 답변까지 실행하고, 개발셋 기준선(Hit@4, 근거 커버리지, 보류 적절성)을 기록한다.
- 근거 목록을 문서 버전·페이지 범위까지 표시하고, 원본 PDF 해당 페이지 열기로 발전시킨다.
- CH02에서 모델 호출과 질문/출력 계약을 LangChain Model·PromptTemplate·LCEL·구조화 출력으로 분리한다.

## Chapter 02 — LangChain 기초 (12/9, FIXTURE)

실행 위치 `book/lessons/advanced-rag/chapter02`, StarterKit `.venv`(Python 3.12.10, langchain-core 1.9.0, pydantic 2.14.4, langchain-openai 1.8.6, `pip check` 충돌 없음). 모든 STEP `mode=FIXTURE model_api_calls=0` — 외부 모델·DB 쓰기 0회.

| STEP | 명령 | 실제 결과 | 판정 |
|---|---|---|---|
| 02 Message | `messages` | system "교육용 합성 자료만 사용. 근거 부족 시 보류." / human 질문 | PASS |
| 03 Prompt | `prompt` ×2, `PROMPT.invoke({})` | system 동일·human만 변경 / 변수 누락 KeyError(question) | PASS |
| 04 invoke | `invoke` 실제 수량 | 8개 (RunnableLambda 가상 AIMessage) | PASS |
| 05 stages | `stages` + CHAIN 타입 | dict → ChatPromptValue → AIMessage → TextAccessor, `isinstance(x,str)` True, str 8개 | PASS |
| 06 LCEL | `invoke` 필요 수량 | 10개 | PASS |
| 07 compare | `compare` | 직접 Python = Chain (8개/10개/보류) | PASS |
| 08 structured | `structured` | `{"answer":"8개","sources":["FALL-01"],"abstained":false}` | PASS |
| 09 Pydantic | `invalid` + A/B/C | VALIDATION_REJECTED / A 수용·일치 True, B 거부(sources 누락·abstained bool_type), C 수용·일치 False | PASS |
| 10 adapter | `adapter` | 두 가상 모델 모두 8개 | PASS |
| 11 batch | `batch` | 3건 입력·3건 출력, 순서 보존 | PASS |
| 12 async/stream | `async`, `stream` | 3건 / 조각 '8','개' (합성 조각, 실제 토큰 아님) | PASS |
| 13 테스트 | `unittest -v test_lesson17_lab` | 8 tests OK | PASS |

STEP 14 회귀: StarterKit `pytest -q tests` 350 passed / 로컬 MOCK health ok, 법령→regulation·예방→prevention, sources 0 / Vercel 최신 커밋 배포 success, 배포본 health·MOCK 두 경로 동일 / 개인 DB 읽기 전용 검증 — 본인 계정, 개인 Schema·extensions USAGE true, `poc_chunks` 3건(1개 문서, 1~3쪽), 벡터 연산 `<=>` 0.0.

#### 확장 실습 B0~B6 (12/10, 공개 저장소 chapter02 파일 동기화 후)

| ID | 명령 | 실제 결과 | 판정 |
|---|---|---|---|
| B0 | `check_personal_db.py` (StarterKit, 읽기 전용) | vector (3, 0.0) / account·schema 본인 일치 / rag_table True / chunks 3 | PASS |
| S08+ | `structured --question "날씨"` | `{"answer":"근거 부족으로 보류","sources":[],"abstained":true}` | PASS |
| B1 | `lesson17_extension.py offline` | 8개+FALL-01 / UNKNOWN_SOURCE_REJECTED / 빈 근거 보류, 모델 호출·DB 쓰기 0 | PASS |
| B2 | `lesson17_extension.py live --approved` (개인 키, 1회, tracing off) | `{"answer":"안전대 실제 수량은 8개입니다.","sources":["FALL-01"],"abstained":false}` — 스키마·출처 검증 통과, 그러나 `synthetic factual check: False`(정답 문자열이 "8개"와 정확히 같지 않음 → 형식 통과 ≠ 정답 일치, 사람이 보면 내용은 맞음) | PASS(형식) / 정확 일치 FAIL 기록 |
| B3 | `lesson17_extension.py measure` | invoke 17.1ms / batch 3.2ms / async 3.6ms / stream 첫 조각 0.52·전체 0.54ms, 모두 match True (합성 지연 없음, 1회 측정 — 첫 실행 초기화 비용이 invoke에 섞임) | PASS |
| S13 | `unittest test_lesson17_lab test_lesson17_extension` | 12 tests OK (공개 저장소 버전 기준) | PASS |
| B4 | `lesson17_extension.py trace --approved` (모델 호출 0) | 출력 8개, LangSmith `ch02-synthetic-lcel` Run 1건 success 682ms, 하위 노드 ChatPromptTemplate(prompt) → mock_model → StrOutputParser(parser). 전송 내용은 합성 문장뿐. Run ID 비공개 보관 | PASS |
| S14 | `check_preview.ps1 -Local` | health ok, 법령→regulation, 예방→prevention, sources {}, 호출 0 | PASS |
| B2(새 버전) | 튜터 제공 새 버전을 `chapter02/lesson17_b2_live.py`로 별도 저장(기존 파일·테스트 보존). `offline` PASS / 승인 없는 `live` → `LIVE HOLD: approval required` / `preflight --env-file` (학생 직접 실행): 키 set(값 숨김)·gpt-6-luna·tracing OFF·base URL default → `PREFLIGHT PASS (network calls=0)`. 새 버전 live는 기존 B2와 같은 호출이라 재실행하지 않음 | PASS |
| B5 | 브랜치 `ch02-lcel-integration`: `api/index.py` 답변 단계를 `build_prompt_input \| ChatPromptTemplate \| ChatOpenAI` LCEL 체인으로 교체, 응답에 `citation_check`(인용 ID ⊆ 이번 검색 후보) 필드만 추가, `personal_db.py`에 계정·Schema 불일치 시 연결 전 HOLD | 새 테스트 10개 PASS(프롬프트 동일성·중괄호 안전·출처 거부·MOCK 계약 불변·계정 HOLD) | PASS |
| B6 | 회귀 | `pytest -q tests` 360 passed(기존 350 + 10) / LIVE 1회(LIVE_MAX_REQUESTS=1): HTTP 200, 3·1·2쪽(0.551/0.446/0.444), 입력 1,381토큰으로 변경 전과 동일(프롬프트 불변 확인), citation_check valid True(인용 1, 미지 0), 두 번째 LIVE 429 / diff 비밀값 검사 0건 / PR #2 Vercel Preview 배포 success (Preview는 Vercel 배포 보호로 302 로그인 리다이렉트 — 공개 접근 차단 확인, production 미변경) | PASS |

- `check_preview.ps1`은 BOM 없는 UTF-8이라 Windows PowerShell 5.1에서 그대로 실행하면 '법령'이 깨져 두 질문 모두 prevention으로 나온다. `Get-Content -Encoding UTF8`로 읽어 실행하면 regulation/prevention이 정상 분기됨을 확인했다(스크립트 파일은 수정하지 않음).

한계: Fixture 결과는 실제 모델 품질·성능을 증명하지 않는다. B2·B6 LIVE는 각 1회 실측이라 품질 통계가 아니다. citation_check는 인용 ID 계약만 확인하며, 인용한 내용이 주장을 뒷받침하는지는 여전히 사람이 원문과 대조한다.

이해도 요약: System=앱 지시, Human=사용자 입력, AI=모델 응답 / Prompt는 틀, Context는 모델에 실제 전달되는 전체 / Runnable은 공통 실행 인터페이스, LCEL `|`은 조합 / JSON 형식·스키마 통과 ≠ 근거 정확(C 사례) / batch는 여러 입력, async는 비동기 인터페이스(자동 속도 향상 아님) / stream은 항상 토큰 단위가 아님 / Adapter는 제공자 차이를 공통 계약으로 감쌈.

#### Chapter 02 공개 저장소 수정 반영 (12/10)
- 튜터 저장소 수정(#67 "수량 평가 보수적 개선")을 받아 `lesson17_extension.py`·테스트를 갱신. 테스트 20개 OK.
- 우리 B2 답 "안전대 실제 수량은 8개입니다."는 새 판정 함수 `synthetic_factual_check`에서 **True**("9개입니다."는 False). 앞서 기록한 "형식 통과 ≠ 정답 문자열 일치" 문제가 교재에서도 고쳐졌다.

## Chapter 03 — 문서 적재·청킹·검색 (12/10, FIXTURE)

| 단계 | 실제 결과 | 판정 |
|---|---|---|
| load / metadata | 합성 3문서, document_id·source·page·version 보존 | PASS |
| split | 3청크, start_index·chunk_id(SHA256) 추가 | PASS |
| embed / store | 8차원 규칙 임베딩, 메모리 저장 3개(영구 DB 아님) | PASS |
| search / retrieve | FALL-01 0.816 > FALL-02 0.408 / 후보 3개 | PASS |
| prompt / ask | 검색 후보가 human 메시지에 JSON으로 들어감 / "안전대 실제 수량 8개" + 출처 | PASS |
| evaluate | Q01~03 Hit@3·coverage 1.0, Q04·05 보류 적절, 호출 0 | PASS |
| manifest | 변경 감지: unchanged A / new C / changed B / removed D | PASS |
| unittest | 15 tests OK | PASS |
| 실제 PDF(D18) | pypdf 글자 수는 정상인데 한글 비율 4~6%(깨짐), pypdfium2 한글 비율 85~91%(정상) | pypdfium2 PASS |
| 회귀 | StarterKit pytest 360 passed | PASS |

교훈: PDF 추출은 "글자가 나왔다"가 아니라 "한글이 제대로 나왔는지"로 확인해야 한다. 상세 기록은 `book/lessons/advanced-rag/chapter03/my_validation.md`.

## Chapter 04 — 검색 전략 비교 (12/10, FIXTURE)

5개 검색 전략(baseline 벡터 / keyword / hybrid / rewrite 질문 재작성 / improved)을 같은 질문 5개·같은 k=3으로 비교했다. 모델 호출 0, 테스트 14개 OK, 회귀 360 passed.

| 비교 | 결과 |
|---|---|
| 공통 5문항 | 5개 전략 모두 Hit@3·MRR·coverage·정답·출처·보류 1.0 → **차이 없음** |
| 별도 진단 "안전대 보유 수량" (k=1) | baseline은 엉뚱한 문서(FALL-02)를 1등으로 찾고 보류 / keyword·hybrid는 맞는 문서를 찾았지만 보류 / **rewrite·improved만 "보유→실제"로 바꿔 "8개" 답변** |
| 버전 필터 | 같은 문서의 옛 버전(v1, 비활성)은 빼고 현재 버전(v2)만 후보로 남김 |
| 지연 | 첫 실행(baseline) 3.95ms, 나머지 0.09~0.23ms → 실행 순서 영향, 전략 차이 아님 |

교훈: 쉬운 질문만으로는 전략 차이가 보이지 않는다. **문서와 다른 표현으로 묻는 질문**을 따로 시험해야 개선 효과가 드러난다. 상세는 `book/lessons/advanced-rag/chapter04/my_validation.md`.

## Chapter 05~07 — LangGraph 그래프·상태·도구 호출 (12/11, FIXTURE)

모두 합성 규칙으로 실행했다(모델 호출 0, DB 쓰기 0). 회귀 StarterKit pytest 360 passed. 상세는 각 chapter의 `my_validation.md`.

| Chapter | 핵심 | 결과 | 테스트 |
|---|---|---|---|
| 05 그래프 | 검색→생성→검증을 그래프 노드로 분리 | 직접 실행과 그래프 결과 5문항 동일. 오류 주입 시 실패 노드 이후는 SKIPPED, 인용 오류는 검증 노드에서 REJECTED 후 보류 | 14 OK |
| 06 상태·출처 이력 | 대화 기억, 스레드 분리, 사람 승인 | 새 질문마다 현재 근거는 비우고 이전 출처는 이력으로 보존. 스레드 간 접근 차단. 재시작하면 기억 사라짐(메모리 전용). 승인 대기→승인/거절/잘못된 입력 각각 정상 처리 | 20 OK |
| 07 도구 호출 | 검색을 "도구"로 부르고 예산·오류 관리 | 복합 질문은 도구 2번 호출로 두 근거 확보. 예산 1이면 보류. 일시 오류는 다른 도구로 복구, 영구 오류는 보류. 검색 이력과 최종 인용을 분리 | 19 OK |

교훈: 검색·생성·검증을 단계로 나누면 **어느 단계에서 실패했는지** 기록이 남고, 실패 이후 단계는 실행하지 않는다. "검색해서 찾은 것"과 "답에 인용한 것"은 다르며 따로 검증해야 한다.

## Chapter 08~10 — 실패 대응·협업 에이전트·MCP·최종 API (12/11, FIXTURE)

모두 합성 규칙으로 실행(모델 호출 0, DB 쓰기 0). 회귀 StarterKit pytest 360 passed. 상세는 각 chapter의 `my_validation.md`.

| Chapter | 핵심 | 결과 | 테스트 |
|---|---|---|---|
| 08 실패 대응(Harness) | 재시도·시간 제한·대체 도구·중복 게시 방지 | 일시 오류는 잠깐 쉬고 재시도, 계속 실패하면 다른 검색기로 전환, 영구 오류·시간 초과는 보류. 같은 답을 두 번 게시하려 하면 기존 결과 재사용(REPLAYED), 내용이 다르면 KEY_CONFLICT | 22 OK |
| 09 역할 분담·MCP | 추락 담당·관리 담당이 나눠 검색 후 합치기 | 순차·병렬 결과와 출처 동일. 한 역할이 실패하면 전체 보류. 담당 밖 도구 호출 차단. **실제 MCP(stdio) 연결 성공**: 도구 목록에 search_fall 하나만 노출, 호출 결과 정상 | 18 OK |
| 10 최종 API | 로그인·세션 주인 확인·출처 검증 후 응답 | 토큰 없으면 401, 남의 세션이면 403, LIVE 요청은 422. 출처가 원본과 하나라도 다르면 응답 거부(503). 문서 버전 교체와 롤백 시뮬레이션 | 21 OK |

교훈: 실패해도 **틀린 답을 내지 않고 보류**하는 것이 기본이다. 출처는 검색부터 최종 응답까지 **원본과 대조**해야 하며, 실제 로그인·PDF 저장소·서명 URL은 아직 미검증이라 운영 완료 판정은 HOLD로 둔다.

### 보안 및 데이터 관리

- **비밀값 보관**: OpenAI API 키, PoC 토큰, LangSmith 키, 개인 DB 비밀번호는 로컬 `.env`에만 둔다. `.env`는 `.gitignore` 대상이며 커밋·Slack·화면 공유에 노출하지 않는다. 토큰을 화면 입력칸에 넣을 때도 값을 출력하지 않았다.
- **DB 권한 최소화**: 공용 Supabase 프로젝트에서 본인 Schema `ax2_apll970502`와 개인 DB 계정만 사용한다. `SUPABASE_SERVICE_ROLE_KEY`와 공용 관리자 비밀번호는 사용하지 않으며(`SUPABASE_URL`도 비움), `scripts/personal_db.py`로 개인 계정 연결만 허용한다. `public` Schema에 실습 테이블을 만들지 않았고, 테이블은 RLS 활성 + anon/authenticated 권한 회수, 검색 함수는 security invoker로 만들었다.
- **LIVE 비용 통제**: 평소 서버는 MOCK(`LIVE_ENABLED=0`)이며 토큰 없는 LIVE 요청은 403으로 차단된다. LIVE는 확인할 때만 `LIVE_MAX_REQUESTS=2`, `CHAT_MAX_TOKENS=800`으로 잠깐 켜고 끝나면 MOCK으로 복구한다. 20종 문서 일괄 유료 적재는 하지 않았다.
- **배포 환경**: 공유 Vercel 프로젝트에는 `OPENAI_API_KEY`를 등록하지 않아 배포본은 MOCK으로만 동작한다.
- **공개 범위**: 원본 PDF(`C:	emp` 등 Git 밖 보관), 실제 민감 질문/답변, 토큰, 보호된 LangSmith Trace URL·Run ID는 공개 저장소에 올리지 않는다. 이 문서에는 공개 가능한 실습 결과와 요약만 기록한다.
- **데이터 출처**: 공식 공개 자료(KOSHA·고용노동부·국토교통부)와 합성 Fixture만 사용하며, 개인정보나 실제 기업 데이터는 등록하지 않는다.
