# 12-pjt



## Career.zip 기획·설계 산출물

| WBS | 산출물 |
|---|---|
| 1.1 | [요구사항·우선순위·Git 협업 규칙](docs/planning/requirements-git.md) |
| 1.3 | [Django 백엔드 구성](docs/backend/django-structure.md) · [ERD](docs/design/erd/README.md) · [REST API 명세](docs/backend/api-spec.md) |
| 1.4 | [Vue 프런트엔드 구성](docs/frontend/vue-structure.md) · [유스케이스](docs/design/usecase/README.md) · [화면 설계](docs/design/wireframes/README.md) |

## 백엔드 실행

저장소 루트에서 Python 3.11로 실행합니다.

```powershell
python -m venv .venv
./.venv/Scripts/python.exe -m pip install -r backend/requirements.txt
./.venv/Scripts/python.exe backend/manage.py migrate
./.venv/Scripts/python.exe backend/manage.py runserver
```

필요한 경우 루트의 `.env.example`을 `.env`로 복사해 값을 설정합니다. 잡알리오·클린아이 수집의 인증키는 `DATA_GO_KR_API_KEY`입니다. `collect_jobs.py`의 수집본은 정규화된 JSON이며, 제출용 Django fixture는 로드 검증 후 준비합니다.

Vue는 개발 중 `/api`를 Django로 프록시합니다. `GET /api/v1/auth/csrf/`로 토큰을 받은 뒤 변경 요청에 `X-CSRFToken`을 보냅니다. 로그인 후에는 갱신된 CSRF 쿠키의 값을 사용합니다. 현재 API는 인증·프로필, 경험 CRUD·분류·텍스트 검색·역량 필터, 지원·전형 기록을 제공합니다. 역량 필터(`?competency=협업`)는 저장된 분석의 역량 태그와 정확히 일치하는 경험을 찾습니다. STAR 분석 생성 API는 아직 구현되지 않았습니다.

개발 모드에서는 `http://localhost:5173`, `http://127.0.0.1:5173`을 CSRF 허용 출처로 설정합니다. 다른 포트 또는 운영 출처는 서버 환경변수 `DJANGO_CSRF_TRUSTED_ORIGINS`에 쉼표로 구분해 지정합니다.

기존 수집본에서 잡알리오 공고 500건 이상을 검증하고 로컬 DB에 적재하려면 마이그레이션 후 아래 명령을 실행합니다.

```powershell
./.venv/Scripts/python.exe backend/manage.py import_job_postings data/job_postings_partial.json --source alio
```

공고 목록과 상세는 `/api/v1/job-postings/`에서 조회합니다. 목록은 `?search=검색어`를 지원합니다. 로그인한 사용자는 `/api/v1/job-posting-recommendations/`에서 접수 중인 공고 추천을 최대 5건 받을 수 있습니다. 현재 추천은 프로필의 희망 직무와 기술을 사용합니다.

## 프런트엔드 실행

Node.js 20 이상에서 실행합니다. 백엔드(`runserver`, 8000번 포트)를 먼저 켜 둡니다.

```bash
cd frontend
npm install
npm run dev    # http://localhost:5173
```

개발 서버가 `/api`를 `http://127.0.0.1:8000`으로 프록시하므로 세션 쿠키와 CSRF가 그대로 동작합니다. 구성은 [Vue 프런트엔드 구성](docs/frontend/vue-structure.md)을 따릅니다. 현재 회원가입·로그인·프로필(F01), 경험 보관함 CRUD·검색·분류·역량 필터(F02), 지원 관리·전형 타임라인(F05) 화면이 API와 연동되어 있고, 나머지 화면은 "준비 중"으로 라우트만 있습니다.

## WBS 2.1 검증 및 확인 방법

2026-12-21, `feature/experience-competency-filter`에서 검증했습니다. Python 3.12.7·Django 5.2.19·Node 24.18.0·Chromium 156 환경이며, Python 3.11 실행은 이번에 검증하지 않았습니다.

| 검증 | 결과 |
|---|---|
| 회원·프로필, 경험·역량 필터, 지원·전형 API 테스트 17개 | 통과 |
| 빈 테스트 DB migration, Django check, migration 누락 검사 | 통과 |
| Vue 빌드, ESLint | 통과 |
| 실제 Chromium 사용자 흐름 1개 | 통과 |

API 테스트에서 CSRF·허용 출처·소유권, 200/201/204/400/403/404/405 응답, 역량 정확 일치·한글 검색·복합 필터·페이지네이션을 확인했습니다. 브라우저에서는 가입·로그인, 프로필 저장·새로고침, 경험 필터·URL 유지·CRUD, 지원·전형 CRUD와 새로고침, 타인 데이터 차단, 로그아웃 후 접근 차단을 확인했습니다.

자동 검증은 의존성 설치 후 루트에서 실행합니다. 아래 Python 명령은 가상환경을 활성화한 상태를 기준으로 합니다.

```powershell
python backend/manage.py test accounts experiences applications
python backend/manage.py check
python backend/manage.py makemigrations --check --dry-run
cd frontend
npm.cmd run build
npx.cmd eslint .
cd ..
```

브라우저 검증은 8000·5173 포트를 비워 두고 실행합니다. 임시 파일 DB와 Vite를 자동으로 생성·정리하며 로컬 개발 DB는 사용하지 않습니다. 동시 요청을 검증하므로 전용 DB 설정이 필요합니다.

```powershell
python -m pip install playwright
python -m playwright install chromium
python backend/manage.py test experiences.browser_checks --settings=config.browser_test_settings
```

직접 확인하려면 위 실행 방법으로 Django와 Vue를 켠 뒤 `http://localhost:5173/signup`에서 가입하고, `/profile`에서 프로필을 저장합니다. `/experiences`에서 경험 등록·검색·수정·삭제를, `/applications`와 지원 상세에서 지원·전형 등록·수정·삭제를 확인합니다. 로그아웃 후 개인 화면은 로그인으로 이동해야 합니다. 역량 필터에는 저장된 분석 태그가 필요합니다. 자동 브라우저 테스트는 합성 분석 데이터로 이 흐름을 검증하며 GMS를 호출하지 않습니다.

남은 범위: 3.3 공고·게시판 화면과 4.1·4.2 전체 연계 검증은 아직 완료하지 않았습니다. 2.4의 API·fixture 검증 결과는 아래에 정리했습니다. 김민지 담당 STAR 생성·자소서 매칭 API는 미구현이며, F08은 현재 `search` 검색과 프로필 직무·기술 기반 추천만 구현되어 있습니다. 명세의 필터·status 필드, 경험 역량 추천, 이용 허용 확인 및 제출용 공고 500건 fixture의 빈 DB 검증은 별도 확인이 필요합니다.

2.1 작업 브랜치는 `feature/experience-competency-filter`이며 사용자 승인으로 로컬 커밋 `909de04`를 만들었습니다. Push는 전체 담당 작업 종료 후 별도 승인으로 진행하고, MR 리뷰·병합도 대기 상태입니다. 간트차트 2.1은 진행 중으로 유지합니다.

## WBS 2.4 게시글·댓글 API 및 fixture

2026-12-21 / `feature/community-api`. 앞선 2.1 커밋을 기반으로 작업했습니다. 아래 구현과 검증은 로컬에서 통과했으며 커밋·push·MR 리뷰·병합은 대기 상태입니다. Vue 게시판 화면은 3.3에서 연결할 예정입니다.

| 메서드 | API (`/api/v1` 기준) | 동작·권한 |
|---|---|---|
| GET / POST | `/posts/` | 공개 목록·검색 / 로그인 사용자 작성 |
| GET / PATCH / DELETE | `/posts/{id}/` | 공개 상세 / 작성자 수정 / 작성자·관리자 삭제 |
| GET / POST | `/posts/{id}/comments/` | 공개 댓글 목록 / 로그인 사용자 작성 |
| PATCH / DELETE | `/posts/{id}/comments/{comment_id}/` | 작성자 수정 / 작성자·관리자 삭제 |

목록은 기존과 동일한 페이지당 20건의 `{count,next,previous,results}` 구조입니다. 게시글은 최신순, 댓글은 작성순이며 같은 시각에는 ID로 정렬합니다. 게시글 제목·본문 검색은 `?q=검색어`, 페이지 이동은 `?page=2`를 사용합니다. 게시글은 `{title,category,body}`, 댓글은 `{body}`를 전송합니다. 분류는 ERD대로 필수 문자열(최대 50자)이며 `information`, `review`, `question`, `free` 등을 사용할 수 있습니다.

작성자 응답은 `{id,username}`만 공개합니다. 작성자·ID·작성 시각·댓글의 상위 게시글은 서버가 정하며 요청으로 바꿀 수 없습니다. 관리자는 다른 사람의 글·댓글을 삭제할 수 있지만 수정할 수 없습니다. 게시글 삭제 시 그 게시글의 댓글만 함께 삭제합니다. 세션 미인증·CSRF 실패·권한 부족은 각각 구분되는 code와 403을 반환하고, 없는 객체나 다른 게시글에 속한 댓글은 404입니다. 생성 201, 조회·수정 200, 삭제 204, 잘못된 입력 400, 미지원 메서드 405를 확인했습니다.

예시 fixture는 `backend/community/fixtures/community_sample.json`입니다. 예시 계정 2개·게시글 2개·댓글 3개를 포함하며, 모두 가상 데이터입니다. 예시 계정은 사용 가능한 비밀번호와 관리자 권한이 없습니다. 작성자 연결은 username 자연키를 사용합니다. 글·댓글은 100001~100003의 고정 ID를 사용하므로 같은 ID가 있는 DB에 로드하면 해당 레코드가 갱신됩니다. 기존 개발 데이터와 분리해 확인하려면 다음 임시 테스트 DB 검증을 사용합니다.

```powershell
python backend/manage.py test community.tests.CommunityFixtureTests
python backend/manage.py test accounts experiences applications community
python backend/manage.py check
python backend/manage.py makemigrations --check --dry-run
```

| 검증 | 결과 |
|---|---|
| 게시판·댓글 API·권한·CSRF·입력·페이지네이션·fixture 테스트 13개 | 통과 |
| 기존 회원·경험·지원 테스트 포함 총 30개 | 통과 |
| 빈 테스트 DB migration 및 fixture 로드·재로드 | 계정 2·글 2·댓글 3, 공개 조회·검색 통과 |
| Django check / migration 누락 검사 | 문제 없음 |
| 실제 Chromium API 흐름 1개 | 통과 |

Chromium 검증은 브라우저의 세션 쿠키·fetch로 예시 데이터 공개 조회, 로그인, 글·댓글 작성·수정, CSRF 없는 수정 거부, 타인 변경 거부, 관리자 수정 거부·삭제 허용, 잘못된 상위 게시글의 댓글 삭제 404, 로그아웃을 확인합니다. Vue 화면 검증과는 별개이며, 이 흐름에서 pageerror는 없었습니다. 앞선 브라우저 검증과 같은 Playwright·Chromium 설치 환경에서 실행합니다.

```powershell
python backend/manage.py test community.browser_checks --settings=config.browser_test_settings
```

직접 API를 확인하려면 비어 있는 개발 DB에 다음 명령으로 예시 데이터를 로드하고 서버를 실행합니다. 이 명령은 실행하는 개발 DB에 데이터를 저장합니다.

```powershell
python backend/manage.py migrate
python backend/manage.py loaddata community_sample
python backend/manage.py runserver 8000
```

- 목록: `http://127.0.0.1:8000/api/v1/posts/`
- 검색: `http://127.0.0.1:8000/api/v1/posts/?q=공공기관`
- 상세: `http://127.0.0.1:8000/api/v1/posts/100002/`
- 댓글 2건: `http://127.0.0.1:8000/api/v1/posts/100002/comments/`

조회는 비로그인으로 가능합니다. 쓰기·권한 흐름은 위 브라우저 테스트로 재현할 수 있습니다. `/community` 화면은 아직 준비 중이며, GMS나 외부 공고 API 없이 이 단위의 검증을 실행할 수 있습니다. 간트차트 2.4는 진행 중이며 완료율을 별도로 산정하지 않았습니다. 3.3 화면 연동, 4.1·4.2 전체 통합과 F08·GMS 의존 항목은 완료로 표시하지 않았습니다.

## Getting started

To make it easy for you to get started with GitLab, here's a list of recommended next steps.

Already a pro? Just edit this README.md and make it your own. Want to make it easy? [Use the template at the bottom](#editing-this-readme)!

## Add your files

* [Create](https://docs.gitlab.com/user/project/repository/web_editor/#create-a-file) or [upload](https://docs.gitlab.com/user/project/repository/web_editor/#upload-a-file) files
* [Add files using the command line](https://docs.gitlab.com/topics/git/add_files/#add-files-to-a-git-repository) or push an existing Git repository with the following command:

```
cd existing_repo
git remote add origin https://lab.ssafy.com/rlathwjd4744/12-pjt.git
git branch -M master
git push -uf origin master
```

## Integrate with your tools

* [Set up project integrations](https://lab.ssafy.com/rlathwjd4744/12-pjt/-/settings/integrations)

## Collaborate with your team

* [Invite team members and collaborators](https://docs.gitlab.com/user/project/members/)
* [Create a new merge request](https://docs.gitlab.com/user/project/merge_requests/creating_merge_requests/)
* [Automatically close issues from merge requests](https://docs.gitlab.com/user/project/issues/managing_issues/#closing-issues-automatically)
* [Enable merge request approvals](https://docs.gitlab.com/user/project/merge_requests/approvals/)
* [Set auto-merge](https://docs.gitlab.com/user/project/merge_requests/auto_merge/)

## Test and Deploy

Use the built-in continuous integration in GitLab.

* [Get started with GitLab CI/CD](https://docs.gitlab.com/ci/quick_start/)
* [Analyze your code for known vulnerabilities with Static Application Security Testing (SAST)](https://docs.gitlab.com/user/application_security/sast/)
* [Deploy to Kubernetes, Amazon EC2, or Amazon ECS using Auto Deploy](https://docs.gitlab.com/topics/autodevops/requirements/)
* [Use pull-based deployments for improved Kubernetes management](https://docs.gitlab.com/user/clusters/agent/)
* [Set up protected environments](https://docs.gitlab.com/ci/environments/protected_environments/)

***

# Editing this README

When you're ready to make this README your own, just edit this file and use the handy template below (or feel free to structure it however you want - this is just a starting point!). Thanks to [makeareadme.com](https://www.makeareadme.com/) for this template.

## Suggestions for a good README

Every project is different, so consider which of these sections apply to yours. The sections used in the template are suggestions for most open source projects. Also keep in mind that while a README can be too long and detailed, too long is better than too short. If you think your README is too long, consider utilizing another form of documentation rather than cutting out information.

## Name
Choose a self-explaining name for your project.

## Description
Let people know what your project can do specifically. Provide context and add a link to any reference visitors might be unfamiliar with. A list of Features or a Background subsection can also be added here. If there are alternatives to your project, this is a good place to list differentiating factors.

## Badges
On some READMEs, you may see small images that convey metadata, such as whether or not all the tests are passing for the project. You can use Shields to add some to your README. Many services also have instructions for adding a badge.

## Visuals
Depending on what you are making, it can be a good idea to include screenshots or even a video (you'll frequently see GIFs rather than actual videos). Tools like ttygif can help, but check out Asciinema for a more sophisticated method.

## Installation
Within a particular ecosystem, there may be a common way of installing things, such as using Yarn, NuGet, or Homebrew. However, consider the possibility that whoever is reading your README is a novice and would like more guidance. Listing specific steps helps remove ambiguity and gets people to using your project as quickly as possible. If it only runs in a specific context like a particular programming language version or operating system or has dependencies that have to be installed manually, also add a Requirements subsection.

## Usage
Use examples liberally, and show the expected output if you can. It's helpful to have inline the smallest example of usage that you can demonstrate, while providing links to more sophisticated examples if they are too long to reasonably include in the README.

## Support
Tell people where they can go to for help. It can be any combination of an issue tracker, a chat room, an email address, etc.

## Roadmap
If you have ideas for releases in the future, it is a good idea to list them in the README.

## Contributing
State if you are open to contributions and what your requirements are for accepting them.

For people who want to make changes to your project, it's helpful to have some documentation on how to get started. Perhaps there is a script that they should run or some environment variables that they need to set. Make these steps explicit. These instructions could also be useful to your future self.

You can also document commands to lint the code or run tests. These steps help to ensure high code quality and reduce the likelihood that the changes inadvertently break something. Having instructions for running tests is especially helpful if it requires external setup, such as starting a Selenium server for testing in a browser.

## Authors and acknowledgment
Show your appreciation to those who have contributed to the project.

## License
For open source projects, say how it is licensed.

## Project status
If you have run out of energy or time for your project, put a note at the top of the README saying that development has slowed down or stopped completely. Someone may choose to fork your project or volunteer to step in as a maintainer or owner, allowing your project to keep going. You can also make an explicit request for maintainers.
