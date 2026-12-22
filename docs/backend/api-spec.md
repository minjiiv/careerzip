# Career.zip — REST API 명세
2026-12-10 설계 / 2026-12-22 WBS 5.1 대조 / 권현주

공통 경로: `/api/v1` · JSON · ID는 정수. 목록은 기본 `{count,next,previous,results}`이며 `?page=`를 사용한다. 현재 페이지 크기는 20건이다. 추천은 명세의 별도 응답 구조를 사용한다. 아래 후속 기록의 작성 당시 미구현 표기보다 현재 라우터·serializer 및 [최신 README](../../README.md)를 우선한다.

## 1. 전체 Endpoint

| 우선순위 | Method | Endpoint | 설명 | Request → Response | 인증 |
|---|---|---|---|---|---|
| 필수 | GET | `/auth/csrf/` | CSRF 토큰 발급 | 없음 → CSRF 쿠키 및 {csrfToken} | 공개 |
| 필수 | POST | `/auth/signup/` | 회원가입 | {username,password} → {id,username} | 공개+CSRF |
| 필수 | POST | `/auth/login/` | 세션 발급 | {username,password} → {id,username} 및 새 세션·CSRF 쿠키 (200) | 공개+CSRF |
| 필수 | POST | `/auth/logout/` | 세션 종료 | 없음 → 204 | 세션+CSRF |
| 필수 | GET / PATCH | `/profile/` | 프로필 조회·수정 | PATCH {major,target_role,skills,certificates,goal} → {id,username,is_staff,major,target_role,skills,certificates,goal} | 본인 |
| 필수 | GET / POST | `/experiences/` | 목록·등록 | GET ?category=&q=&competency= / POST {title,category,organization,role,started_on,ended_on,description?,outcomes,keywords} → 경험 | 본인 |
| 필수 | GET / PATCH / DELETE | `/experiences/{id}/` | 경험 조회·수정·삭제 | PATCH 경험 변경 필드 → 경험, DELETE 204 | 본인 |
| 필수 | GET / POST / PATCH | `/experiences/{id}/analysis/` | STAR 조회·생성·수정 | POST 기존 경험으로 생성 / PATCH {situation,task,action,result,competency_tags,strengths,gaps} → 분석 객체 (재생성 200) | 본인 |
| 필수 | GET / POST | `/applications/` | 지원 목록·등록 | GET ?status= / POST {company,role,posting_url,deadline,status,values,job_posting_id?} → 지원 객체 | 본인 |
| 필수 | GET / PATCH / DELETE | `/applications/{id}/` | 지원 상세·수정·삭제 | PATCH 지원 변경 필드 → 지원 객체, DELETE 204 | 본인 |
| 필수 | GET / POST | `/applications/{id}/stages/` | 전형 이력·등록 | POST {stage,scheduled_at,outcome,memo} → 전형 객체 | 본인 |
| 필수 | PATCH / DELETE | `/applications/{id}/stages/{stage_id}/` | 전형 수정·삭제 | PATCH 전형 변경 필드 → 전형 객체, DELETE 204 | 본인 |
| 필수 | GET / POST | `/applications/{id}/essays/` | 문항 목록·등록 | POST {question,draft,experience_ids} → 자소서 객체 | 본인 |
| 필수 | GET / PATCH / DELETE | `/applications/{id}/essays/{essay_id}/` | 문항 상세·수정·삭제 | PATCH {question,draft,experience_ids} → 자소서 객체, DELETE 204 | 본인 |
| 필수 | POST | `/applications/{id}/essay-matches/` | 문항별 경험 매칭 | {essay_id} → {required_skills,matches:[{experience_id,reason,direction,keywords,duplicate}]} (200) | 본인 |
| 심화 | POST | `/applications/{id}/essay-feedback/` | 자소서 AI 첨삭 | {essay_id,draft} → {summary,strengths,improvements:[{issue,suggestion}],rewrites:[{before,after}]} (200). 화면의 초안(20~5,000자)과 저장된 문항으로 첨삭하며 결과는 저장하지 않음. 초안에 없는 문장을 고친 예시는 제외 | 본인 |
| 필수 | GET | `/job-postings/` | 공고 목록·검색 | ?q=&status=&region=&career=&job_category=&saved=1 → {count,as_of,last_synced_at,results:[{id,title,organization,job_category,region,career,deadline,status,is_bookmarked}]} | 공개, `saved=1`은 로그인 필요 |
| 보완 | GET / POST | `/job-postings/refresh/` | 잡알리오 갱신 상태 확인·요청 | 없음 → {status,last_synced_at}. POST는 CSRF 필요. 최근 1분 갱신 결과를 재사용 | 공개 |
| 필수 | GET | `/job-postings/{id}/` | 공고 상세 | 없음 → {id,title,organization,job_category,region,career,open_date,deadline,status,source_url,is_bookmarked} | 공개 |
| 추가 | PUT / DELETE | `/job-postings/{id}/bookmark/` | 내 관심 공고 저장·해제 | 없음 → {is_bookmarked}. 같은 요청을 반복해도 저장 항목은 하나만 유지 | 로그인 및 CSRF 필요 |
| 필수 | GET | `/job-posting-recommendations/` | 맞춤형 공고 추천 | 없음 → {results:[{id,title,score,matched_keywords}],needs_profile} | 세션 |
| 권장 | GET | `/dashboard/` | 통계와 임박 마감 | 없음 → {totals,stage_rates,stage_counts,role_counts,skills,experience_usage,upcoming} | 본인 |
| 심화 | GET / POST | `/strategy-reports/` | 리포트 이력·생성 | POST {} → {id,metrics,advice:[{title,action,evidence}],created_at}. 지원 1건 이상 필요 | 본인 |
| 필수 | GET / POST | `/posts/` | 게시글 목록·작성 | GET ?q= / POST {title,category,body} → 게시글 | GET 공개 / POST 세션 |
| 필수 | GET / PATCH / DELETE | `/posts/{id}/` | 게시글 상세·수정·삭제 | PATCH {title,category,body} → 게시글, DELETE 204 | GET 공개 / 작성자 / 작성자·관리자 |
| 필수 | GET / POST | `/posts/{id}/comments/` | 댓글 조회·작성 | POST {body} → {id,author,body,created_at} | GET 공개 / POST 세션 |
| 필수 | PATCH / DELETE | `/posts/{id}/comments/{comment_id}/` | 댓글 수정·삭제 | PATCH {body} → 댓글, DELETE 204 | 작성자 / 작성자·관리자 |
| 심화 | GET / POST | `/applications/{id}/interview-question-sets/` | 예상 면접 질문 조회·생성 | POST {experience_ids}로 본인 경험 1~5건 선택 → {id,experience_ids,questions:[{question,follow_up,intent}],created_at}. 질문 3개 | 본인 |
| 심화 | GET / POST | `/applications/{id}/interview-notes/` | 복기 노트 조회·작성 | POST {interview_date,actual_questions,answers,strengths,improvements} → 노트 | 본인 |
| 심화 | GET / PATCH / DELETE | `/applications/{id}/interview-notes/{note_id}/` | 노트 상세·수정·삭제 | PATCH 변경 필드 → 노트, DELETE 204 | 본인 |

## 2. 공통 응답·권한 규칙 (세부 제안)

| 상태 코드 | 처리 |
|---|---|
| 200 | 정상 조회·수정·로그인·AI 매칭, 기존 STAR 재생성 |
| 201 | 회원가입, 객체 생성, 최초 STAR 분석 생성 |
| 204 | 삭제·로그아웃 성공, 응답 본문 없음 |
| 400 | 필수값 누락, 날짜 오류, 유효하지 않은 필드·경험 ID |
| 403 | 세션 미인증 또는 CSRF 실패(DRF SessionAuthentication), 공개 객체 수정 권한 없음 |
| 404 | 없는 ID, 다른 사용자의 비공개 객체, 상위 ID에 속하지 않은 하위 객체 |
| 502 / 504 | 외부 AI 응답 오류 / 시간 초과; 기존 기록 유지 |

모든 POST/PATCH/DELETE는 CSRF 검증. Django 로그인/회원가입에도 명시적으로 적용. 읽기 전용 ID·owner·author는 서버에서 설정. 날짜 YYYY-MM-DD, 일시 ISO 8601(+09:00 또는 UTC), JSON 배열의 기본값은 빈 배열. 403 응답은 화면에서 미인증·CSRF 실패·권한 부족을 구분하도록 `detail`과 `code`(`not_authenticated`, `csrf_failed`, `permission_denied`)를 함께 반환하는 계약을 제안한다. 그 외 오류는 DRF 기본 `{"detail":"..."}` 또는 필드별 메시지 구조를 유지한다.

## 3. 필수 API 예시

### 경험 등록 — POST /api/v1/experiences/
```json
{"title":"생산관리 현장실습","category":"internship","organization":"기업명","role":"실습생","started_on":"2026-01-01","ended_on":"2026-02-01","description":"경험 상황 및 수행 내용","outcomes":"실제 성과","keywords":["생산관리","데이터 분석"]}
```
201: 요청 필드와 서버 발급 `id` 반환. 예시는 테스트용 가상 값이다. `description`은 기존 기획서에 없던 추가 제안.

### STAR 분석 — POST /api/v1/experiences/1/analysis/
요청 본문 `{}`: 서버가 해당 경험 원문을 가져와 GMS 호출.
```json
{"id":1,"experience_id":1,"situation":"상황","task":"과제","action":"실행","result":"결과","competency_tags":["문제해결"],"strengths":["강점"],"gaps":["확인할 내용"]}
```
최초 201, 재생성 200. PATCH로 사용자 수정. 분석 전이면 GET 404.

### 지원 등록 — POST /api/v1/applications/
```json
{"company":"예시기업","role":"생산관리","posting_url":"https://example.com/job","deadline":"2026-12-24","status":"planned","values":"협업과 문제해결","job_posting_id":null}
```
201: 요청 필드와 `id` 반환. 공고와 연결하지 않아도 등록 가능.

### 자기소개서 경험 매칭 — POST /api/v1/applications/1/essay-matches/
요청: `{"essay_id":3}`
```json
{"required_skills":["협업"],"matches":[{"experience_id":1,"reason":"문항 요구 역량과 경험의 관련성","direction":"실제 행동과 결과 중심 서술","keywords":["협업"],"duplicate":false}]}
```
200: 본인 경험만 최대 3개. 결과 ID 검증 후 반환. 추천은 초안 저장과 분리; 실제 사용 경험은 Essay POST/PATCH의 experience_ids로 저장.

### 자기소개서 AI 첨삭 — POST /api/v1/applications/1/essay-feedback/
요청: `{"essay_id":3,"draft":"저장하지 않은 초안도 보낼 수 있습니다."}`
```json
{"summary":"문항 의도에 맞는 경험을 골랐습니다.","strengths":["행동이 구체적임"],"improvements":[{"issue":"결과가 짧음","suggestion":"결과와 배운 점을 덧붙이기"}],"rewrites":[{"before":"초안의 한 문장","after":"고친 문장"}]}
```
200: 잘한 점 1~3개, 고칠 점 1~3개, 고친 문장 0~2개. 회사·직무·인재상·문항·초안만 GMS에 보낸다. 초안은 저장하지 않으며 400(초안 20자 미만·5,000자 초과), 404(다른 사용자의 문항), 502/504(AI 오류·시간 초과)를 반환한다.

### 채용공고 추천 — GET /api/v1/job-posting-recommendations/
```json
{"results":[{"id":1,"title":"예시 채용공고","score":85,"matched_keywords":["생산관리"]}],"needs_profile":false}
```
200: 접수 중인 공고 최대 5개. 제목·직종과 희망 직무 일치도 60%, 공고 키워드와 프로필 기술·경험 역량 일치도 40%로 계산한다. 한 항목의 입력이 없으면 나머지 항목으로 계산한다. 두 항목 모두 입력이 없으면 `needs_profile=true`와 빈 목록, 접수 중 후보가 없거나 일치 점수가 모두 0이면 `needs_profile=false`와 빈 목록을 반환한다.

2026-12-21 / `minji-day2` F08 보완 계약:

- 목록은 기존 `search`와 `q`를 모두 지원한다. 공백이 아닌 `q`가 있으면 우선 사용하며, 나머지는 기존 DRF 검색과 동일하게 제목·기관·직종·지역에서 검색한다. 둘 다 전달하면 두 검색을 결합하지 않는다.
- `region`, `career`, `job_category`는 앞뒤 공백을 제거한 부분 일치 필터이며 검색·상태 필터와 AND 결합한다. 빈 필터는 무시하고, 필터링 후 기존 20건 페이지네이션을 적용한다.
- 목록·상세의 `status`는 한국 날짜 기준 `upcoming`(접수 전), `open`(시작일 ≤ 오늘 ≤ 마감일), `closed`(마감 경과 또는 성공적으로 수집한 잡알리오 접수 목록에서 제외), `unknown`(날짜 누락 또는 시작일 > 마감일)이다. 목록에서 동일한 값으로 필터링하고 유효하지 않은 상태는 400을 반환한다. 목록의 `as_of`는 상태 판정에 사용한 한국 날짜이고 `last_synced_at`은 마지막으로 성공한 잡알리오 동기화 시각이다. 동기화 이력이 없으면 `last_synced_at`은 null이다. 이전 공고와 기존 지원 연결은 유지된다.
- 경험 역량은 본인 소유 `ExperienceAnalysis.competency_tags`만 사용한다. 프로필 기술과 합쳐 대소문자·공백을 정규화하고 중복 제거한다. 역량만 있어도 추천 가능하다. 기술·역량 점수는 일치한 고유 키워드 수 / 본인 고유 기술·역량 수 × 40이며, 없는 입력 항목의 가중치는 제외하고 100점으로 환산한다.
- 양의 점수만 추천하며 점수 내림차순 → 마감일 → 공고 ID 순으로 최대 5건을 반환한다. `matched_keywords`는 일치한 기술·역량, 기존 추가 필드 `matched_role`은 일치한 희망 직무다. 공개 공고 응답에는 사용자 경험이나 분석 내용을 넣지 않는다.
- 기존 `search`를 사용하는 Vue 목록 호출과 응답 필드를 보존한다. 당시 API 보완 단위에서는 상태 필터 컨트롤과 상태 표시를 추가하지 않았으며, 2026-12-22 [WBS 3.3 후속 작업](../verification/wbs33-job-filters.md)에서 화면에 연결했다.

### 게시글 등록 — POST /api/v1/posts/
```json
{"title":"취업 정보 공유","category":"information","body":"공개할 내용"}
```
201: `{id, title, category, body, author, created_at, comment_count}`. 작성자는 서버에서 지정. 게시글·댓글의 author는 공개용 `{id,username}`으로 반환한다.

### 권현주 UI 개선 연동 계약 (2026-12-22)

- `GET /posts/?category=question&q=검색어`처럼 분류와 제목·본문 검색을 AND로 결합한다. `category`는 앞뒤 공백을 제거한 정확 일치이고 빈 값은 전체, 없는 분류는 빈 목록이다. 기존 분류 데이터도 그대로 조회할 수 있다. 필터 적용 후 기존 20건 페이지네이션을 사용한다.
- 게시글 목록·상세의 읽기 전용 `comment_count`는 해당 글의 전체 댓글 수다. 새 게시글의 등록 응답에서는 0이다. 목록 조회에서 DB 집계로 계산하므로 게시글마다 댓글 조회를 반복하지 않는다.
- 공고 상세에도 상태 판정에 사용한 한국 날짜 `as_of`를 반환한다. 목록·상세 화면의 D-day는 이 날짜와 마감일을 기준으로 계산하고 접수 중 공고에만 표시한다.
- 공고 목록·상세의 읽기 전용 `application_id`는 로그인 사용자가 해당 공고에 연결한 최신 지원 기록 ID이며, 기록이 없거나 비로그인이면 null이다. 타인의 지원 ID는 반환하지 않는다. 같은 공고의 추가 지원 등록은 허용하며 상세 화면에서 기존 기록과 추가 등록을 구분한다.
- 목록에서 상세로 이동할 때 `returnTo` 쿼리에 목록 주소를 보존한다. 공고는 `/jobs`, 게시판은 `/community` 목록 주소만 사용하며 새로고침·로그인·게시글 수정·댓글 페이지 이동 후에도 목록 복귀 조건을 유지한다.

## 4. 프런트엔드 연동

- `GET /dashboard/`는 로그인한 사용자 본인의 기록만 집계한다. `stage_counts`는 지원의 현재 상태별 건수이며 `totals.in_progress`는 지원 완료·서류·필기·면접 상태의 합이다. `stage_rates`의 `passed`와 `decided`는 단계별 합격 건수와 합격·불합격이 기록된 전형 수다. 역량은 해당 태그를 가진 경험 수, 경험 활용은 해당 경험을 연결한 자소서 문항 수다. 마감 목록은 한국 날짜 기준 오늘부터 7일 뒤까지이며 종료된 지원은 제외한다.
- [Vue 구성](../frontend/vue-structure.md)의 세션 확인은 `GET /profile/`을 사용한다. 지원 상태는 `planned`, `submitted`, `document`, `written`, `interview`, `accepted`, `rejected`를 제안한다. 전형 단계·결과 값은 [ERD](../design/erd/README.md)의 DBML을 기준으로 연동한다.
- 경험 `description` 추가, 열거형 최종값, 날짜 필수 여부, 페이지 크기, GMS 응답 모델, 공고 상태 매핑은 팀 확인이 필요하다.
- 목록 응답 필드의 추가/변경은 프론트 담당자와 먼저 공유하고 적용.
- 개인 리소스·하위 리소스 접근, 글 작성자 권한, 중복 연결, AI 응답 실패 등은 구현 시 테스트.

## 5. minji-day2 F03·F04 구현 및 연동 계약 (2026-12-21)

- STAR 분석은 본인 경험의 저장된 원문으로만 생성한다. POST 본문은 `{}`이고 최초 생성 201, 성공한 재생성 200이다. GET은 생성 전 404, PATCH는 일곱 분석 필드만 수정하며 `id`, `experience_id`는 읽기 전용이다. 사용자 수정 후에도 재생성에 성공하면 새 결과로 갱신하며, 외부 오류·시간 초과·구조 검증 실패 때는 저장된 분석을 변경하지 않는다.
- 자소서 응답은 `{id, question, draft, experience_ids, updated_at}`이다. 문항 목록·등록·상세·PATCH·삭제는 모두 상위 지원의 본인 소유 여부를 먼저 검사한다. PATCH에서 `experience_ids`를 생략하면 연결을 유지하고 `[]`이면 해제한다. 중복·없는 경험·타인 경험의 연결 요청은 400이며 초안과 기존 연결을 함께 보존한다. 지원 삭제 시 자소서·연결을 삭제하고 경험 자체는 보존한다.
- 매칭은 `{essay_id}`로 호출한다. 해당 지원의 본인 문항만 처리한다. 경험이 없으면 GMS를 호출하지 않고 `{required_skills:[], matches:[]}`를 반환한다. 후보는 본인 경험의 키워드·저장된 분석 역량과 문항·직무·인재상 문자열 일치수를 기준으로 정렬하고, 동점은 최근 ID 순으로 최대 20건을 외부에 전송한다. 적절한 후보가 없으면 AI도 빈 matches를 반환할 수 있다.
- 외부 결과의 추천은 최대 3건이며 실제 전송한 본인 후보 ID 중 중복되지 않는 정수만 허용한다. 응답 시점에도 경험의 존재·소유권을 다시 검사한다. 알 수 없는 키, 잘못된 자료형, 누락된 필드, 초과 개수는 AI 오류 502로 처리한다. 매칭 호출은 초안·실제 사용 경험 연결을 자동 저장하지 않으며 사용 경험은 Essay POST/PATCH로 별도 저장한다.
- `duplicate`는 AI에 맡기지 않는다. 같은 사용자 소유 지원 중 회사명의 모든 공백 제거·대소문자 정규화 결과가 같은 지원의 **다른 문항**에서 사용한 경험인지 서버가 계산한다. 현재 문항 자체, 다른 회사, 다른 사용자의 문항은 제외한다.
- GMS 클라이언트는 서버의 `GMS_API_KEY`, `GMS_MODEL`, `GMS_TIMEOUT_SECONDS`(기본 25, 1~25초)를 사용한다. 연결 제한시간은 5초이며 자동 재시도·리다이렉트 추적을 하지 않는다. 모델·키 미설정은 502와 `code=ai_not_configured`, 일반 외부 오류는 502와 `code=ai_error`, 시간 초과는 504와 `code=ai_timeout`을 반환한다. 제공자 응답 본문·요청 헤더·개인 원문을 오류 응답이나 로그에 넣지 않는다.
- 정상·실패·보존 회귀 검증은 모의 GMS HTTP 응답을 사용한다. 2026-12-21 후속 확인에서 로컬 설정 모델의 실제 GMS STAR 생성(201)·경험 매칭(200) 및 JSON object 응답을 검증했다. 계정의 전체 모델 목록·잔여 크레딧·호출 한도는 미확인이다.
- 당시 F03/F04 Vue 화면 연결은 후속 작업이었으며, 이후 WBS 3.2에서 구현하고 [필수 흐름 QA](../verification/sojeong-qa.md)로 검증했다. [당시 API 검증 및 실행 안내](../verification/minji-day2-ai.md)도 보존한다.
