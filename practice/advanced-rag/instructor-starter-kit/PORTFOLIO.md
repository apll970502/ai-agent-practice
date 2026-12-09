# My Safety RAG Portfolio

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
| LLM API · LangSmith | 실제 적재·LIVE 질의·Trace | HOLD (LIVE 키·전송 범위 안내 대기) |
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
| 임베딩 모델 | text-embedding-3-small (1536차원, 코드 고정) — 실제 호출 NOT_RUN |
| 채팅 모델 | 강사 공지 대기 — NOT_RUN |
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
| 실제 적재·LIVE·LangSmith·개발셋 기준선 | HOLD — LIVE 모드와 비밀키 사용은 강사 보안 검토 후 별도 안내 예정 |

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

- 측정 ms는 `fixture_rag.py` 프로세스 실행 전체 시간(파이썬 시작 포함)이다. LLM 토큰이나 실제 RAG 지연이 아니다. 이전 강의 기록이 없어 개선·악화 비교는 미측정.

**④ PDF 출처 추적 / Supabase Storage·003 마이그레이션 — NOT_RUN**

| 항목 | 상태 |
|---|---|
| PDF 사용·업로드 승인 | HOLD (재배포·외부 저장 승인 미확인) |
| document_id 및 SHA256 | 웹용 `d0b34baa…6bd83b` 기록, document_id 미정 |
| Storage 버킷/경로 | NOT_RUN (공용 프로젝트, 버킷 생성 권한·승인 없음) |
| 청크 페이지 매핑 | NOT_RUN (`poc_chunks` 없음, 003 미적용) |
| 원본 PDF 접근·페이지 이동 | NOT_RUN (미구현) |
| 비인가 접근 차단 | NOT_RUN (미구현) |

### 16.6 종료 체크 (12/8 기준)

| 검증 항목 | 실제 결과 / 증거 | 상태 |
|---|---|---|
| pytest | `day1-ui` (a0e5ab6) `pytest -q tests` 350 passed, 실패 0 | PASS |
| API health / MOCK 2경로 | 로컬·Vercel MOCK 계약 M01~M04 일치 | PASS |
| 문서 권리·품질·해시 | 공식 PDF 2개 SHA256 기록, 파서 비교, 품질 Gate | PASS |
| 청킹 예제 및 Supabase 실제 SQL | 청킹 overlap 설명, STEP 08 합성 벡터 id 1/2·1536·거리 0/1 | PASS |
| 실제 적재·검색·생성 (핵심) | OpenAI 키·서버 설정·`public.poc_chunks` 미제공 | HOLD |
| 개인 React / 빌드 | 근거 후보 목록 직접 구현, `npm run build` 성공, 계약 보존 | PASS |
| LangSmith 자동 Trace | LangSmith 키·프로젝트 미제공 | HOLD |
| 개인 PR / PORTFOLIO.md | 개인 Fork PR #1 (`day1-ui` → 본인 main), 본 문서 | PASS |
| 기준선 평가 (개발셋) | LIVE 미실행 — Fixture 5/5와 합산하지 않음 | HOLD |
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
