# ERD 설계 — WBS 1.3
[DBML 원본](./erd.dbml)을 dbdiagram.io에 붙여넣으면 테이블 관계도를 편집할 수 있다.

![Career.zip ERD](./erd.png)

| 관계 | 카디널리티 | 삭제·검증 규칙 |
|---|---|---|
| User → Experience | 1:N | 사용자별 분리 |
| Experience → ExperienceAnalysis | 1:0..1 | UNIQUE FK, 경험 삭제 시 CASCADE |
| User → Application | 1:N | 사용자별 분리 |
| JobPosting → Application | 1:N (지원에서 공고는 선택) | 공고 삭제 SET_NULL |
| Application → StageRecord / Essay | 각각 1:N | 지원 삭제 CASCADE |
| Essay ↔ Experience | M:N | EssayExperience 복합 UNIQUE, 소유자 일치; 연결 삭제 CASCADE |
| User → Post / Comment | 각각 1:N | 작성자 권한 |
| Post → Comment | 1:N | 게시글 삭제 CASCADE |
| User → StrategyReport | 1:N | 심화, 본인만 조회 |
| Application → InterviewQuestionSet / InterviewNote | 각각 1:N | 심화, 지원 소유자만 접근·삭제 CASCADE |

추가 결정 제안: 필드 길이·필수 여부와 enum은 DBML 기준으로 합의. 경험 분류 예시 `internship`, `project`, `education`, `part_time`, `activity`, `other`; 게시판 분류 예시 `information`, `review`, `question`, `free`. 종료일 미입력 허용(진행 중 경험), 입력 시 시작일 이상. stage 상태는 전형 이력, application 상태는 현재 전형 현황으로 관리하며 MVP에서는 지원 상태를 사용자가 직접 변경(자동 동기화 여부는 팀 합의).

필수 모델은 10개(User, Experience, ExperienceAnalysis, Application, StageRecord, Essay, EssayExperience, JobPosting, Post, Comment), 심화는 3개(StrategyReport, InterviewQuestionSet, InterviewNote). F06은 기존 데이터를 집계하므로 별도 저장 모델이 필요하지 않다.
