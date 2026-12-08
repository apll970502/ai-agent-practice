# My Safety RAG Portfolio

## Chapter 01 — Basic RAG baseline

기록일: 2026-12-07 · 기준 코드 SHA: `3b90f863ccfd44d6e2824b829c588fc2909a45fe` (공개 원본 main과 동일)

### 서비스 목적과 대상 사용자

- 현장 작업자와 안전관리자가 산업안전 문서를 찾고 **출처(문서·페이지)를 직접 확인**하도록 돕는 교육용 파일럿이다.
- 근거가 부족하거나 충돌하면 답하지 않고 보류한다. 현장 판단과 법적 적합성의 최종 결정을 대체하지 않는다.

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
