# Career.zip — Django 백엔드 구성
2026-12-10 / 권현주 / WBS 1.3 / 설계 초안

## 1. 기술 구성
Django + DRF + SQLite, Vue 3 SPA(Vite, Pinia, Vue Router, Axios). 외부 API는 Django 서버만 호출. Chart.js와 vue-chartjs는 권장 대시보드 단계에 사용한다. 자세한 Vue 구성은 [프런트엔드 설계](../frontend/vue-structure.md)를 참고한다.

```text
12-pjt/
├─ backend/
│  ├─ manage.py
│  ├─ config/                 # settings, urls, wsgi/asgi
│  ├─ accounts/               # User, 인증, 프로필
│  ├─ experiences/            # Experience, ExperienceAnalysis
│  ├─ applications/           # Application, StageRecord, Essay, EssayExperience
│  ├─ careers/                # JobPosting, 수집 명령, 추천
│  ├─ community/              # Post, Comment
│  ├─ insights/               # 공통 GMS 호출, 통계, StrategyReport
│  ├─ interviews/             # 심화 질문 세트, 복기 노트
│  ├─ fixtures/               # 이용 허용된 실제 공고 데이터
│  ├─ requirements.txt
│  └─ .env.example
├─ frontend/                  # Vue 담당 영역
├─ docs/
│  ├─ planning/              # 요구사항, Git 협업
│  ├─ backend/               # Django 구성, API 명세
│  ├─ frontend/              # Vue 구성
│  └─ design/                # ERD, 유스케이스, 와이어프레임
├─ .gitignore
└─ README.md
```
위 트리의 `backend/`와 `frontend/`는 구현 예정 디렉터리다. 앱별 `models.py`, `serializers.py`, `views.py`, `urls.py`, `tests.py`를 기본으로 하고 추천·AI·수집 등 복잡한 로직은 `services.py` 또는 `services/`로 분리한다.

| 앱 | 모델 및 책임 | 개발 연계 |
|---|---|---|
| accounts | User(AbstractUser), 세션 인증·프로필 | F01 권현주 |
| experiences | Experience, ExperienceAnalysis | F02 권현주 / F03 김민지 |
| applications | Application, StageRecord, Essay, EssayExperience | F05 권현주 / F04 김민지와 계약 공유 |
| careers | JobPosting, 수집 관리 명령, 추천 서비스 | F08 김민지 |
| community | Post, Comment | F09 권현주 |
| insights | StrategyReport, 공통 GMS 클라이언트, 통계 | F06·F07 김민지 |
| interviews | InterviewQuestionSet, InterviewNote | F10·F11 심화 |

## 2. 모델/API 공통 원칙
- 사용자 모델은 최초 migration 전에 `AUTH_USER_MODEL = 'accounts.User'`를 설정하는 방식 제안. Django 기본 password 해싱을 사용하고 비밀번호 해시를 응답하지 않는다.
- 모든 개인 모델 조회는 `request.user` 또는 상위 Application 소유자로 제한한다. owner/author는 요청 JSON을 신뢰하지 않고 서버가 지정한다.
- 없는 리소스 또는 다른 사람의 비공개 객체는 404, 공개 게시글의 수정·삭제 권한 부족은 403으로 처리하는 정책을 제안한다.
- EssayExperience는 복합 유일 제약 및 같은 소유자 검증. Essay의 experience_ids 갱신은 원자적으로 처리한다.
- ExperienceAnalysis는 경험별 최대 1개; 재생성은 성공 후 덮어쓰고 실패 시 기존 데이터를 유지한다.
- 지원 데이터는 공고 FK 없이 직접 등록할 수 있다. 공고 삭제 시 SET_NULL, 지원 삭제 시 연결 전형·자소서·심화 면접 기록 CASCADE.

## 3. 보안 설계 (NF02·NF04)
| 항목 | 방안 |
|---|---|
| 인증 | DRF SessionAuthentication, Django 로그인/로그아웃 |
| CSRF | 초기 GET /api/v1/auth/csrf/ → 변경 요청에 X-CSRFToken; 로그인 후 갱신된 토큰 사용 |
| 권한 | 개인 리소스 본인만; 글·댓글 공개 조회, 인증 작성, 작성자 수정·삭제, 관리자 삭제 |
| 외부 API 키 | Django 환경변수 GMS_API_KEY, DATA_GO_KR_API_KEY, DJANGO_SECRET_KEY; python-dotenv |
| Vue | 비밀키 금지, Vite proxy /api → Django; 운영 같은 출처 사용 |
| 쿠키 | 세션 HttpOnly, 운영 HTTPS에서 Secure 활성화; CSRF 검증 유지 |
| 로그 | API 키·개인 경험/자소서 원문 기록 금지 |

`.env.example` 예시 (값 미기입):
```dotenv
DJANGO_SECRET_KEY=
GMS_API_KEY=
DATA_GO_KR_API_KEY=
```
`.gitignore` 후보: `.env`, `.env.*`(단 `!.env.example`), `.venv/`, `__pycache__/`, `*.pyc`, `node_modules/`, `dist/`, `db.sqlite3`(공고 데이터는 허용된 fixture로 공유).

## 4. 구현 전 결정 필요 사항
- 경험 원문/상황을 별도 필드로 받을지: 기존 Experience 필드에 원문이 없으므로 `description`(TextField) 추가를 제안. [ERD](../design/erd/README.md)와 [API 명세](./api-spec.md)에 반영했으며 팀 확인 필요.
- 공고 상태: `open_date`, `deadline`을 기반으로 계산. 날짜가 부족하면 unknown으로 분류하고 추천에서 제외하는 보수적 정책 제안. 잡알리오 공고의 접수 시작일과 마감일은 수집 코드에서 표준화한다.
- 전형 상태/경험 분류/게시판 분류의 enum은 [ERD](../design/erd/README.md)의 제안값을 팀원과 합의.
- 같은 회사의 경험 중복 기준: 본인 Application의 company 공백 제거·대소문자 정규화 기준으로 다른 Essay에서 사용한 경험을 검사하는 초기 방식 제안. 회사 ID 표준화는 추후 검토.
- GMS 모델·크레딧, 실제 공고 수집 가능 건수 및 저장·공유 이용 조건은 외부 확인 담당자의 결과가 나오기 전 미확정.

## minji-day2 F03·F04 구현 메모 (2026-12-21)

- `applications`에 ERD의 Essay·EssayExperience 및 마이그레이션 0002를 추가했다. 기존 지원·전형 모델은 유지하고 자소서·사용 경험 연결만 추가한다. 연결은 유일 제약과 API 소유권 검사로 보호한다.
- `experiences/ai.py`, `applications/ai.py`는 각각 저장된 본인 경험의 STAR 분석과 문항별 후보 매칭·ID 검증·같은 회사 중복 계산을 수행한다.
- `insights/gms.py`와 `validation.py`는 모델 없는 공통 Python 모듈이다. 현재 단계에서는 설치 앱으로 등록하지 않으며, F06·F07 모델·화면을 구현한 것으로 판단하지 않는다.
- 새 자소서 경로를 `config/urls.py`에 추가했고, 환경변수는 서버 설정과 `.env.example`에 이름·기본 제한시간만 추가했다. 키 값은 `.env`에만 두며 저장소에는 넣지 않는다. 실제 GMS 검증과 F03/F04 Vue 연동 상태는 [세 번째 단위 기록](../verification/minji-day2-ai.md)을 따른다.
