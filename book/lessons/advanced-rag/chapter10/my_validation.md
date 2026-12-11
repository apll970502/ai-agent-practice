# Chapter 10 검증 기록 (apll970502) — pdf_provenance_e2e_gate 결과

> 교육 목적 실습 기록. `lesson25_api.py`의 임시 토큰은 실제 Supabase Auth가 아니다(배포 금지 코드).

- 공개 저장소 `60e3aa1`에서 chapter10 동기화, `lesson25_lab.py` blob `fda2e0d32b9d…`, FIXTURE, 모델 호출 0. 원본 JSON `C:\temp\ch10_raw\`
- API는 서버를 띄우지 않고 FastAPI TestClient(프로세스 내부)로 확인

| 항목 | 상태 | 커밋/환경 | 실제 증거 |
|---|---|---|---|
| 로컬 단위·API 테스트 | PASS | `60e3aa1`, 로컬 | Ran 21 tests OK / evaluate single·sequential·parallel 모두 True / health 200 FIXTURE live_enabled False / UI 200 / 토큰 없음·잘못된 토큰 401 / 사용자 B가 A 세션 질의·조회 403 / live true·추가 필드·빈 질문 422 / 정상 200 COMPLETED 8개 FALL-01 p1 + trace_id / 복합 질문 sequential·parallel FALL-01·MGMT-01 / 날씨 ABSTAINED sources [] |
| PDF ID·페이지·SHA256 일치 | PASS(합성) / 실제 NOT_RUN | 로컬 | 응답 sources의 document_id·chunk_id·page·version·source가 합성 corpus와 모두 일치해야 반환(불일치 시 503). 실제 PDF는 Chapter 03에서 D18 SHA256·페이지만 확인 |
| Supabase Auth·RLS·Storage | NOT_RUN | — | 승인 환경 없음 |
| 서명 URL·만료·원문 페이지 이동 | NOT_RUN | — | 미구현 |
| 활성 버전 전환·롤백 | PASS(시뮬레이션) | 로컬 | documents: diff new C·removed D·changed B·unchanged A, 롤백 시 원상복구 / release: 증거 없으면 HOLD, fixture-v1→v2 승격 시뮬레이션 후 v1 롤백 |
| LIVE·MCP·브라우저 E2E | MCP stdio PASS(Chapter 09) / 나머지 NOT_RUN | 로컬 | — |
| CI·Preview·배포·AgentOps | 부분 | — | 개인 PR #2 Vercel 배포 success(Preview 보호로 UI 미확인), trace_id와 상태만 로그 |

판정: 로컬·합성 범위 PASS. 실제 Auth·Storage·signed URL·운영 배포가 미검증이므로 운영 배포 및 실서비스 완료 판정은 **HOLD**.
