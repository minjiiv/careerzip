# WBS 5.1 · 권현주 산출물 정리

2026-12-22. 간트차트의 5.1(README·Git 기록·설계·fixture 점검)을 정리했다. 기획 일정은 12/23~24, 선행 작업은 4.1·4.2다. 이번 작업은 산출물 정리이며 다른 담당자의 상태·발표 자료·진행률을 변경하지 않는다.

## 산출물 확인

| 요구사항 | 결과·위치 |
|---|---|
| 팀원·역할, 목표·구현 범위 | [README](../../README.md)에 실제 기능·URL·추가 기능과 제한을 정리 |
| 실행·환경변수·데이터 로드 | Windows 명령, 빈 DB fixture 로드, 키 미설정 동작, 전체 테스트 실행 위치 정리 |
| ERD | [관계도·DBML](../design/erd/README.md) 대조. 수집 상태 모델·비활성 필드·면접 경험 ID 스냅샷 추가. 초기 PNG는 초기 이미지라고 명시 |
| API·Django·Vue 설계 | 현재 경로·앱 위치·페이지 크기·후속 구현 기록 반영. 기획서·Use Case·와이어프레임은 설계 자료로 연결 |
| 추천 알고리즘 | 직무 60·기술/역량 40, 입력 존재 여부에 따른 환산, 접수 중 필터, 동점 정렬, 최대 5건과 한계 설명 |
| 핵심 기능·AI 활용 | F01~F11 및 추가 첨삭·달력, AI 입력·결과 검증·실패 시 보존, 로컬 목표 저장 범위를 정리 |
| 구현 과정·배운 점 | 실제 코드·검증 이력에 근거한 교훈과 김소정·김민지·권현주별 비전공자 관점의 단계별 회고 초안. 사용자 요청으로 작성했으며 팀원 확인 전 초안임을 명시 |
| Git 협업·브랜치 용도·캡처 | [Git 기록](git-collaboration.md), 실제 로컬 로그 캡처. GitLab 웹 커밋·리뷰 화면은 미확보 |
| 공식 요구사항 대응 | README에 F1301~F1304·NF1301~NF1304의 PDF 쪽수, 구현 위치, 실제·모의 검증 구분과 보류 사항 연결 |
| 기능별 실행 화면 | 아래 15개 기능 화면과 Git 이력 1개, [manifest](../evidence/wbs51/manifest.json)·재현 스크립트 제공 |
| 실제 공고 fixture | 공고 529건. 빈 DB 로드·재로드, 원본·보고서 재현성, 페이지 전수 조회·검색·추천 검사 통과 |
| 커뮤니티 fixture | 예시 계정 2개·글 2개·댓글 3개. 빈 DB 로드·재로드와 공개 조회 검사 통과 |

기존 README의 초기 구현·QA 이력은 [별도 보관](../verification/implementation-history.md)했다. 당시 미구현·미병합·테스트 수와 현재 상태를 섞지 않는다.

## 화면 증빙

모든 이미지는 현재 Vue·Django 실행 화면이며, 사용자 기록은 임시 DB의 합성 데이터다. 공고는 제출용 실제 스냅샷을 로드했다. STAR·리포트·면접 질문은 저장한 예시이고, 자소서 추천·첨삭은 모의 AI 결과를 실제 API·validator와 연결했다. 이번 캡처에서 실제 GMS 호출이나 개발 DB 변경은 없었다.

로그인 후 맞춤 채용공고는 실제 Django 추천 API의 계산 결과다. 제출 fixture의 접수 중 공고 직종을 합성 계정의 희망 직무로 설정하고, 양의 점수·추천 근거·최대 5건과 반환 공고의 저장 접수 기간을 검증했다. 공고 추천 응답을 모의 처리하거나 fixture 공고의 날짜를 바꾸지 않았다.

| 파일 | 내용 |
|---|---|
| [01-start.png](../evidence/wbs51/01-start.png) | 시작 화면 (12/23 화면 개편 후 같은 크기·경로로 다시 캡처) |
| [02-jobs-public.png](../evidence/wbs51/02-jobs-public.png) | 공고 529건 공개 목록 |
| [03-job-filters.png](../evidence/wbs51/03-job-filters.png) | 상태·지역 적용과 경력·직종 입력 |
| [04-profile.png](../evidence/wbs51/04-profile.png) | 프로필 |
| [05-experiences.png](../evidence/wbs51/05-experiences.png) | 경험 보관함 |
| [06-star.png](../evidence/wbs51/06-star.png) | 경험 상세·저장된 STAR |
| [07-applications.png](../evidence/wbs51/07-applications.png) | 지원 목록 |
| [08-calendar.png](../evidence/wbs51/08-calendar.png) | 지원·전형 일정 달력 |
| [09-essays.png](../evidence/wbs51/09-essays.png) | 저장한 자소서 문항·초안·사용 경험 |
| [10-community.png](../evidence/wbs51/10-community.png) | 예시 게시글 목록 |
| [11-dashboard.png](../evidence/wbs51/11-dashboard.png) | 본인 지원 기록 집계 |
| [12-reports.png](../evidence/wbs51/12-reports.png) | 저장된 전략 리포트 |
| [13-interview.png](../evidence/wbs51/13-interview.png) | 예상 질문·꼬리질문·의도와 복기 |
| [14-git-history.png](../evidence/wbs51/14-git-history.png) | 실제 로컬 Git 이력. GitLab 웹 UI가 아님 |
| [15-essay-ai.png](../evidence/wbs51/15-essay-ai.png) | 모의 AI 경험 추천·첨삭 결과 |
| [16-job-recommendations.png](../evidence/wbs51/16-job-recommendations.png) | 로그인 후 실제 공고 추천과 점수·직무 근거 |

재현: 저장소 루트에서 `python docs/tools/capture_wbs51.py`. 현재 환경의 Python에 Django·Playwright 및 Chromium, `frontend/node_modules`가 필요하다. 임시 SQLite와 동적 포트를 사용하고 종료 시 정리한다. 공개 스냅샷의 날짜를 바꾸지 않으므로 재실행 날짜에 따라 공고 접수 상태·결과 건수는 달라질 수 있다. [manifest](../evidence/wbs51/manifest.json)는 캡처 날짜와 기준 커밋을 기록한다.

## 이번에 실행한 검증

| 검사 | 결과 |
|---|---|
| `cd backend; python manage.py test --noinput` | 104개 통과 |
| `python backend/manage.py test careers.test_fixtures community.tests.CommunityFixtureTests --noinput --verbosity 2` | 10개 통과. 전체 104개에 포함되는 별도 상세 재실행이며 추가 개수로 합산하지 않음 |
| `python backend/manage.py test careers.filter_ui_checks --settings=config.browser_test_settings --noinput` | Chromium 5개 통과 |
| `python docs/tools/capture_wbs51.py` | 추천 결과 검증을 추가한 화면 캡처 시나리오 1개 통과, JS pageerror 없음 |
| Django check·`makemigrations --check --dry-run` | 통과, 모델 변경 없음 |
| `cd frontend; npx.cmd eslint .; npm.cmd run build` | 통과 |
| 문서·캡처 점검 | 관련 문서의 로컬 링크와 캡처 16개 파일 존재 확인, `git diff --check` 통과 |
| 간트차트 보존 비교 | 열린 Excel에서 B35·G35·H35만 변경. 모든 시트의 다른 셀 값·수식·셀 서식, 병합 영역·행 높이·열 너비·인쇄 설정·여백 보존 확인 |

fixture의 상세 실행 로그는 [fixture-check.txt](../evidence/wbs51/fixture-check.txt)에 있다. 외부 공고 링크 전수 접근, 실제 GMS 재호출, 전체 기존 브라우저 시나리오·다른 브라우저 엔진·운영 배포는 이번에 재검증하지 않았다. 과거 실호출·통합 QA는 날짜가 있는 [기존 검증 문서](../verification/minji-wbs42.md)를 참고한다.

## 제출 전 남은 확인

- 사용자 요청에 따라 이번 작업은 로컬 커밋까지 진행하며 푸시·MR 생성·병합은 실행하지 않는다. 간트의 완료 정의는 PR 병합까지이므로 현재 **진행 중, 산출물 기준 추정 90%**로 유지한다. 이 수치는 테스트 통과율이 아니다.
- GitLab 웹 커밋 캡처는 현재 이력으로 준비할 수도 있지만, 사용자의 최종 이력 정리 의도에 맞춰 5.2·5.3 이후 추가하는 것으로 보류한다. 로컬 캡처로 PDF의 GitLab 화면 요구를 충족했다고 표시하지 않는다. PDF는 반드시 5.2·5.3 이후에만 캡처하도록 요구하지는 않는다.
- 팀원별 회고는 비전공자 관점의 초안으로 각 팀원의 확인·수정이 남아 있다. PDF가 지정한 Python 3.11에서의 재검증도 아직 수행하지 않았다.

5.2 발표 자료·리허설, 5.3 최종 발표·제출·담당 강사 Maintainer 확인의 상태와 자료는 이 작업에서 변경하지 않는다. GitLab의 팀원 리뷰·승인 여부 역시 로컬 로그만으로 확인했다고 쓰지 않는다.
