# 김민지 minji-day2 — 첫 작업 단위: F08 API 보완

2026-12-21. 기준 커밋 `8ae1bf0`(권현주 작업이 병합된 master)에서 사용자 지정 브랜치 `minji-day2`를 생성했다. 문서의 feature/fix 접두사 대신 사용자 지정 이름을 적용했다. 기존 추적 파일의 미커밋 변경은 없었으며 Excel 임시 잠금 파일은 보존했다. 이후 사용자 승인으로 첫 단위를 로컬 커밋 `d3e9496`으로 기록했다. Push·MR 생성·병합은 실행하지 않았다.

## 구현 결과

| 항목 | 이번 단위 결과 |
|---|---|
| 검색 | 기존 `search` 보존, 명세의 `q` 추가. 공백이 아닌 `q` 우선 |
| 필터 | `status`, `region`, `career`, `job_category` 지원. 검색과 AND 결합 후 20건 페이지네이션 |
| 상태 응답 | 목록·상세의 `status`: `upcoming`, `open`, `closed`, `unknown` |
| 접수 기간 | 한국 날짜 기준 시작일·마감일 포함. 날짜 누락·역전은 unknown으로 추천 제외 |
| 맞춤 추천 | 본인 프로필 기술 + 본인 경험 분석 역량의 합집합. 정규화·중복 제거 후 기존 60:40 가중치 적용 |
| 추천 경계 | 양의 점수만, 점수·마감일·ID 순 최대 5건. 입력 부족과 후보 없음 구분 |
| Vue 호환 | 기존 search 호출 및 응답 필드 유지. 공유 추천 카드 설명을 기술·역량으로 갱신 |
| 데이터 모델 | 변경 없음. 마이그레이션 불필요 |

상태는 저장된 접수 기간으로 계산한 값이다. 원천 공고의 조기 마감·취소 상태 확인을 대신하지 않는다. 공개 목록·상세에는 사용자 경험·분석 데이터를 포함하지 않는다. 관리자도 다른 사용자의 분석을 추천 입력으로 사용하지 않는다.

공통 계약 변경 이유·영향은 수정 전에 사용자에게 안내했다. `docs/backend/api-spec.md`에 파라미터 우선순위·상태값·추천 산식을 기록했다. 설정·라우터·ERD·모델은 수정하지 않았다. 기존 브라우저 테스트는 추천 문구 기대값 한 곳만 갱신했다.

## 검증

- API 테스트: 새 F08 테스트 12개 + 기존 회원·경험·지원·게시판·연계 테스트 35개 = 47개 통과. 별도 테스트 DB를 생성·폐기하며 개발 DB에 테스트 데이터를 적재하지 않았다.
- Django `check`, `makemigrations --check --dry-run`: 오류 없음, 모델 변경 없음.
- Vue 프로덕션 빌드 및 ESLint(자동 수정 없이 실행): 통과.
- Chromium 브라우저 테스트 7개 통과(기존 흐름 6개 + 경험 역량만 사용하는 추천·지원 등록 1개). 첫 실행에서 추천 문구를 확인하는 기존 기대값이 실패했고, 해당 문구 한 곳을 갱신한 뒤 7개 전체를 재실행해 통과했다.
- `git diff --check`: 통과.

```powershell
# 저장소 루트. Python 3.12.7 환경에서 의존성 설치 후 검증했다.
.\.venv\Scripts\python.exe backend/manage.py test careers accounts experiences applications community.tests community.test_integration --noinput
.\.venv\Scripts\python.exe backend/manage.py test careers.ui_checks.ExperienceRecommendationUITests --settings=config.browser_test_settings --noinput

# frontend 폴더에서
npm.cmd run build
node node_modules/eslint/bin/eslint.js .
```

브라우저 클래스는 기존 F08·F09 UI 시나리오 6개를 상속하고 경험 역량만 있는 계정의 홈·공고 추천 및 지원 등록 시나리오 1개를 추가한다. 합성 공고·프로필·분석과 임시 파일 DB를 사용하며 GMS·공고 수집 API를 호출하지 않는다. 실제 공고 500건 제출 검증의 근거로 사용하지 않는다. 포트 8000·5173이 비어 있어야 한다.

## 직접 실행 및 화면 확인

새 PC에서 준비하는 경우:

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r backend/requirements.txt
# 브라우저 자동 테스트용 개발 도구
.\.venv\Scripts\python.exe -m pip install playwright
.\.venv\Scripts\python.exe -m playwright install chromium

cd frontend
npm.cmd ci --no-audit --no-fund
```

이번 F08 API는 외부 키 없이 실행 가능하다. `.env.example`에는 서버 전용 `DJANGO_SECRET_KEY`, `GMS_API_KEY`, `DATA_GO_KR_API_KEY` 이름만 있다. 실제 키·GMS 모델·계정 한도는 이 단위에서 확인하지 않았다. 운영 환경은 유효한 `DJANGO_SECRET_KEY`를 설정해야 하며 `.env`는 커밋하지 않는다.

개발 DB 초기화·실행은 저장소 루트의 첫 번째 터미널에서:

```powershell
.\.venv\Scripts\python.exe backend/manage.py migrate
.\.venv\Scripts\python.exe backend/manage.py runserver
```

두 번째 터미널에서:

```powershell
cd frontend
npm.cmd run dev -- --host 127.0.0.1
```

1. `http://127.0.0.1:5173/signup`에서 새 계정을 만들고 `/login`으로 로그인한다. 수동 확인용 계정과 비밀번호는 직접 지정한다. 자동 브라우저 테스트의 `ui-author` 등은 테스트 중에만 존재하며 종료 후 삭제된다.
2. `/profile`에서 희망 직무 또는 기술을 저장한다. `/jobs`에서 검색·상세·원문 링크·추천 근거와 최대 5건을 확인하고 `/`에서 같은 추천 영역을 확인한다.
3. 추천 공고 상세에서 **지원 관리에 추가 → 지원 정보 확인 → 등록**을 누르면 생성된 지원 상세로 이동한다. 로그아웃하면 추천 대신 로그인 안내가 표시된다.
4. 과거 실제 수집본에 접수 중 공고가 없으면 빈 추천이 정상이다. 직접 추천을 확인할 때는 아래 합성 공고를 로컬 개발 DB에 추가하고 프로필 기술을 `Python`으로 저장한다. 이 명령은 수동 실행 시 개발 DB에 검증용 공고 한 건을 만든다. 제출용 실제 공고 수에 포함하면 안 된다.

```powershell
.\.venv\Scripts\python.exe backend/manage.py shell -c "from careers.models import JobPosting; from django.utils import timezone; from datetime import timedelta; d=timezone.localdate(); JobPosting.objects.update_or_create(source='qa-demo',provider_id='minji-f08',defaults={'title':'[검증용] Python 공고','organization':'검증기관','job_category':'개발','region':'부산','career':'신입','open_date':d,'deadline':d+timedelta(days=7),'keywords':['Python'],'fetched_at':timezone.now(),'source_url':'https://example.com/jobs/demo'})"
```

경험 역량만으로 추천하는 흐름은 위 자동 브라우저 테스트로 재현할 수 있다. 현재 STAR 화면에는 분석 생성 기능이 없어 실제 GMS로 역량을 생성하는 수동 사용자 흐름은 아직 검증할 수 없다.

API 확인 주소:

- 목록·검색·필터: `http://127.0.0.1:8000/api/v1/job-postings/?q=개발&status=open&region=부산&career=신입&job_category=개발`
- 기존 검색 호환: `http://127.0.0.1:8000/api/v1/job-postings/?search=개발`
- 상세: `http://127.0.0.1:8000/api/v1/job-postings/<공고ID>/`
- 추천: `http://127.0.0.1:5173/api/v1/job-posting-recommendations/`(Vue와 같은 출처의 로그인 세션 사용)

당시 검증에서는 Vue의 상태·지역·경력·직종 필터 컨트롤과 status 표시가 미구현이었으며 새 필터를 API로 검증했다. 2026-12-22 후속 작업에서 목록 필터와 상태 표시를 연결했다. 구현 범위와 검증 결과는 [WBS 3.3 채용공고 목록 필터](wbs33-job-filters.md)를 참고한다. WBS 전체 완료 여부와 다른 담당자의 진행률은 변경하지 않는다.

## 남은 작업과 의존성

| WBS | 현재 상태·다음 작업 |
|---|---|
| 1.2 | 기존 완료 표시와 별개로 이용 조건·저장/공유/fixture 허용 근거 및 GMS 모델·한도·키 설정은 이번 단위 미검증 |
| 2.2 공고 데이터 | 기존 정규화 JSON과 import 테스트는 존재. 제출용 Django fixture·이용 허용 확인·빈 DB loaddata 검증은 미완료. 이번 단위는 제출용 fixture를 만들지 않음 |
| 2.3 F03·F04 | API·공통 GMS 클라이언트 구현 및 성공/실패·데이터 보존 검증 미착수 |
| 3.2 화면(김소정) | 경험 상세 STAR는 안내 문구, 자소서는 준비 중 화면. F03·F04 API 구현 후 화면 연동·브라우저 검증 필요 |
| 3.4 F06 | 필수 4.1·4.2가 미완료이므로 선행 조건 미충족, 착수 보류 |
| 4.1·4.2 | 이번 F08 보완 범위 외 실제 fixture·외부 AI·자소서 포함 전체 통합 검증은 미완료 |
| Git | 사용자 승인 로컬 커밋 `d3e9496`. Push·MR 생성·팀원 리뷰·병합은 별도 승인 및 후속 작업 |

간트차트는 이번 단위에서 변경하지 않았다. WBS 전체를 완료로 판단하지 않았으며 다른 담당자의 상태·진행률도 변경하지 않았다. Excel 임시 잠금 파일은 사용자 파일로 보존했다. 문서의 이전 담당자 기록은 이력으로 유지한다.

제안 커밋 메시지: `feat: 채용공고 필터와 경험 역량 기반 추천 API 보완`
