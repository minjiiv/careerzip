# ERD 설계 — WBS 1.3
[DBML 원본](./erd.dbml)을 dbdiagram.io에 붙여넣으면 테이블 관계도를 편집할 수 있다.

![Career.zip 초기 ERD](./erd.png)

위 PNG는 2026-12-10 초기 설계 이미지다. 2026-12-22 WBS 5.1에서 현재 Django 모델과 대조한 DBML에는 `JobPosting.source_inactive`, 수집 상태 `JobPostingSync`, `InterviewQuestionSet.experience_ids`를 반영했다. 최신 관계는 아래 다이어그램과 DBML을 기준으로 한다.

```mermaid
erDiagram
    User ||--o{ Experience : owns
    Experience ||--o| ExperienceAnalysis : analyzes
    User ||--o{ Application : owns
    JobPosting o|--o{ Application : links
    Application ||--o{ StageRecord : tracks
    Application ||--o{ Essay : contains
    Essay ||--o{ EssayExperience : uses
    Experience ||--o{ EssayExperience : reused
    User ||--o{ Post : writes
    Post ||--o{ Comment : contains
    User ||--o{ Comment : writes
    User ||--o{ StrategyReport : saves
    Application ||--o{ InterviewQuestionSet : prepares
    Application ||--o{ InterviewNote : reviews
    JobPostingSync {
        string source PK
        datetime last_success_at
        datetime last_attempt_at
        datetime lease_until
    }
```

`JobPostingSync`는 개별 공고와 FK 관계가 없는 수집 제어 테이블이다. 면접 질문의 `experience_ids`는 선택 당시 ID 스냅샷 JSON으로, 경험 FK 관계를 나타내지 않는다. 상태·날짜 조건의 검증은 DB 제약과 API serializer에서 함께 처리한다.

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

현재 앱 모델은 필수 도메인 10개(User, Experience, ExperienceAnalysis, Application, StageRecord, Essay, EssayExperience, JobPosting, Post, Comment), 구현된 심화 3개(StrategyReport, InterviewQuestionSet, InterviewNote), 수집 제어 1개(JobPostingSync)로 총 14개다. Django 내장 auth/session/admin 모델은 이 수에 포함하지 않는다. F06은 기존 데이터를 집계하므로 별도 저장 모델이 필요하지 않다.
