# WBS 4.2 필수 QA

`feature/minji-wbs42-qa`에서 Django, Vue, Chromium을 띄우고 임시 DB로 검증했다. 잡알리오 검증에는 제출용 공고 fixture를 사용했고 GMS 오류와 성공 응답은 모의로 재현했다.

| 시나리오 | 확인 결과 |
|---|---|
| 잡알리오 공고 | 빈 DB에 고유 공고 529건을 로드했다. Vue 검색·상세·원문 링크, 접수 중 맞춤 추천 최대 5건, 추천 공고의 지원 등록을 확인했다. |
| 경험 상세 STAR 재분석 | 504 시간 초과와 502 응답 오류를 각각 안내했다. 직접 수정해 저장한 결과가 화면과 DB에 남았고, 다시 시도하면 새 분석이 표시됐다. |
| 자기소개서 경험 추천 | 502 응답 오류와 504 시간 초과를 각각 안내했다. 작성 중인 미저장 초안과 DB에 저장된 초안·사용 경험 연결이 유지됐고, 다시 시도하면 추천 결과가 표시됐다. |
| 회귀 검증 | Django 자동 테스트 82개, Vue 빌드, ESLint 통과. |

기존 GMS 정상 응답의 화면 확인은 [WBS 4.1 QA](sojeong-qa.md)에 기록되어 있다. 총 크레딧 한도와 잔여 크레딧은 [WBS 1.2 완료 기록](minji-day2-ai.md#wbs-12-완료)에 정리했다.

## 재현

저장소 루트에서 아래 명령을 실행한다. Playwright Chromium과 Vue 의존성이 설치되어 있어야 하며, 8000·5173 포트를 사용한다.

```powershell
.\.venv\Scripts\python.exe backend/manage.py test insights.browser_checks.AIAPIThroughBrowserTests.test_browser_session_csrf_star_edits_matching_and_failure_preservation careers.fixture_ui_checks.CollectedFixtureUITests.test_real_fixture_public_search_detail_recommendations_and_application --settings=config.browser_test_settings --noinput
Push-Location backend
..\.venv\Scripts\python.exe manage.py test --noinput
Pop-Location
```
