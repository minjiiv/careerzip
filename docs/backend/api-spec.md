# Career.zip — REST API 명세
2026-12-10 / 권현주 / WBS 1.3 / 설계 초안

공통 경로: `/api/v1` · JSON · ID는 정수. 목록은 기본 `{count, results}`이며 `?page=`를 사용한다. 페이지 크기는 연동 전에 합의한다. 추천은 명세의 별도 응답 구조 사용.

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
| 필수 | GET | `/job-postings/` | 공고 목록·검색 | ?q=&status=&region=&career=&job_category= → {count,results:[{id,title,organization,job_category,region,career,deadline,status}]} | 공개 |
| 필수 | GET | `/job-postings/{id}/` | 공고 상세 | 없음 → {id,title,organization,job_category,region,career,open_date,deadline,status,source_url} | 공개 |
| 필수 | GET | `/job-posting-recommendations/` | 맞춤형 공고 추천 | 없음 → {results:[{id,title,score,matched_keywords}],needs_profile} | 세션 |
| 권장 | GET | `/dashboard/` | 통계와 임박 마감 | 없음 → {totals,stage_rates,stage_counts,role_counts,skills,experience_usage,upcoming} | 본인 |
| 심화 | GET / POST | `/strategy-reports/` | 리포트 이력·생성 | POST 기존 집계 사용 → {id,metrics,advice,created_at} | 본인 |
| 필수 | GET / POST | `/posts/` | 게시글 목록·작성 | GET ?q= / POST {title,category,body} → 게시글 | GET 공개 / POST 세션 |
| 필수 | GET / PATCH / DELETE | `/posts/{id}/` | 게시글 상세·수정·삭제 | PATCH {title,category,body} → 게시글, DELETE 204 | GET 공개 / 작성자 / 작성자·관리자 |
| 필수 | GET / POST | `/posts/{id}/comments/` | 댓글 조회·작성 | POST {body} → {id,author,body,created_at} | GET 공개 / POST 세션 |
| 필수 | PATCH / DELETE | `/posts/{id}/comments/{comment_id}/` | 댓글 수정·삭제 | PATCH {body} → 댓글, DELETE 204 | 작성자 / 작성자·관리자 |
| 심화 | GET / POST | `/applications/{id}/interview-question-sets/` | 예상 면접 질문 조회·생성 | POST {experience_ids} → {id,questions:[{question,follow_up,intent}]} | 본인 |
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

### 채용공고 추천 — GET /api/v1/job-posting-recommendations/
```json
{"results":[{"id":1,"title":"예시 채용공고","score":85,"matched_keywords":["생산관리"]}],"needs_profile":false}
```
200: 접수 중인 공고 최대 5개. 제목·직종과 희망 직무 일치도 60%, 공고 키워드와 프로필 기술·경험 역량 일치도 40%로 계산한다. 한 항목의 입력이 없으면 나머지 항목으로 계산한다. 두 항목 모두 입력이 없으면 `needs_profile=true`와 빈 목록, 접수 중 후보가 없거나 일치 점수가 모두 0이면 `needs_profile=false`와 빈 목록을 반환한다.

2026-12-21 / `minji-day2` F08 보완 계약:

- 목록은 기존 `search`와 `q`를 모두 지원한다. 공백이 아닌 `q`가 있으면 우선 사용하며, 나머지는 기존 DRF 검색과 동일하게 제목·기관·직종·지역에서 검색한다. 둘 다 전달하면 두 검색을 결합하지 않는다.
- `region`, `career`, `job_category`는 앞뒤 공백을 제거한 부분 일치 필터이며 검색·상태 필터와 AND 결합한다. 빈 필터는 무시하고, 필터링 후 기존 20건 페이지네이션을 적용한다.
- 목록·상세에 `status`를 추가한다. 한국 날짜 기준 `upcoming`(접수 전), `open`(시작일 ≤ 오늘 ≤ 마감일), `closed`(마감 경과), `unknown`(날짜 누락 또는 시작일 > 마감일)이다. 목록에서 동일한 값으로 필터링하고 유효하지 않은 상태는 400을 반환한다. 원천 API의 조기 마감·취소 상태를 검증한 것은 아니며, 현재 저장된 접수 기간으로 계산한 상태다.
- 경험 역량은 본인 소유 `ExperienceAnalysis.competency_tags`만 사용한다. 프로필 기술과 합쳐 대소문자·공백을 정규화하고 중복 제거한다. 역량만 있어도 추천 가능하다. 기술·역량 점수는 일치한 고유 키워드 수 / 본인 고유 기술·역량 수 × 40이며, 없는 입력 항목의 가중치는 제외하고 100점으로 환산한다.
- 양의 점수만 추천하며 점수 내림차순 → 마감일 → 공고 ID 순으로 최대 5건을 반환한다. `matched_keywords`는 일치한 기술·역량, 기존 추가 필드 `matched_role`은 일치한 희망 직무다. 공개 공고 응답에는 사용자 경험이나 분석 내용을 넣지 않는다.
- 기존 `search`를 사용하는 Vue 목록 호출과 응답 필드를 보존한다. 상태 필터 컨트롤 및 상태 표시는 이번 API 보완 단위에서 추가하지 않았다.

### 게시글 등록 — POST /api/v1/posts/
```json
{"title":"취업 정보 공유","category":"information","body":"공개할 내용"}
```
201: `{id, title, category, body, author, created_at}`. 작성자는 서버에서 지정. 게시글·댓글의 author는 공개용 `{id,username}`으로 반환한다.

## 4. 프런트엔드 연동
- [Vue 구성](../frontend/vue-structure.md)의 세션 확인은 `GET /profile/`을 사용한다. 지원 상태는 `planned`, `submitted`, `document`, `written`, `interview`, `accepted`, `rejected`를 제안한다. 전형 단계·결과 값은 [ERD](../design/erd/README.md)의 DBML을 기준으로 연동한다.
- 경험 `description` 추가, 열거형 최종값, 날짜 필수 여부, 페이지 크기, GMS 응답 모델, 공고 상태 매핑은 팀 확인이 필요하다.
- 목록 응답 필드의 추가/변경은 프론트 담당자와 먼저 공유하고 적용.
- 개인 리소스·하위 리소스 접근, 글 작성자 권한, 중복 연결, AI 응답 실패 등은 구현 시 테스트.
