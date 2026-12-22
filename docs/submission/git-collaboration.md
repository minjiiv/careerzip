# Git 협업 기록 · WBS 5.1

2026-12-22, 로컬 Git 이력의 기준 HEAD `efb5bd9`. 제출 저장소는 [13-pjt](https://lab.ssafy.com/rlathwjd4744/13-pjt)이며 기본 병합 대상은 `master`다.

## 규칙과 실제 적용

| 규칙 | 확인한 증빙·한계 |
|---|---|
| 최신 master에서 기능·수정 브랜치 사용 | 아래 기능별 브랜치와 병합 커밋에서 작업 단위를 확인 |
| feat/fix/docs/test 등 목적별 커밋 | 기능 구현, UI 연결, 오류 수정, QA·문서 커밋이 구분되어 있음 |
| master 직접 push 대신 MR | `Merge branch '…' into 'master'` 커밋과 MR !15 생성·병합 이력 확인 |
| 팀원 리뷰 후 병합 | 로컬 병합 이력만으로 리뷰어·승인 여부를 확정할 수 없음. GitLab에서 리뷰·승인 기록 별도 확인 필요 |
| 충돌은 양측 변경 목적 확인 후 해결 | 로컬 이력만으로 실제 충돌·대화 과정을 단정하지 않음. 없던 충돌 사례를 작성하지 않음 |
| 키는 서버 환경변수로 관리 | `.env` Git 제외, `.env.example`만 추적. 실제 키는 문서·캡처에 포함하지 않음 |

초기 규칙은 [요구사항·Git 규칙](../planning/requirements-git.md)에 있다. 초기 `12-pjt` 표기를 현재 원격 `13-pjt` 기준으로 바로잡았다. `minji-day2`는 실제로 사용한 예외 이름이며 feature 접두사를 사용했다고 바꾸어 기록하지 않는다.

## 브랜치 용도와 대표 커밋

| 브랜치 | 용도 | 대표 커밋·병합 |
|---|---|---|
| `feature/experience-competency-filter` | 회원·프로필·경험·지원 API, 경험 역량 필터 | `909de04` |
| `feature/community-api` | 게시글·댓글 권한과 fixture | `092a8cc` |
| `feature/jobs-community-ui` | 채용공고 추천·게시판 UI 연결 | `269cfe1` |
| `feature/hyeonju-wbs42-review` | 로그아웃·마감 조회 오류와 연계 QA | `1294e5b`, 병합 `8ae1bf0` |
| `minji-day2` | F08 필터 API, 529건 fixture, GMS STAR·매칭 | `d3e9496`, `34f37f6`, `7e92ca8`, 병합 `368d9a2` |
| `feature/star-essay-ui` | STAR·자소서 화면과 필수 QA | `d188aa2`, `9c3ce32`, 병합 `6c29ece` |
| `feature/minji-wbs42-qa` | 실제 fixture·AI 오류·갱신 QA | `9079e85`, `bf5f903`, 병합 `3a69448` |
| `feature/wbs-4-3-advanced` | 전략 리포트·예상 면접 질문·복기 | `7eef537`, `591d72a`, 병합 `8c51059` |
| `feature/essay-feedback-calendar` | AI 자소서 첨삭·지원 일정 달력 | `563d092`, `62b1c4b`, `d4c28eb`, 병합 `eba2df5` |
| `feature/job-list-filters` | WBS 3.3 상태·지역·경력·직종 UI | `29b5dc8`, 병합 `fcaef1d`, [MR !15](https://lab.ssafy.com/rlathwjd4744/13-pjt/-/merge_requests/15) |
| `docs/final-presentation` | 간트 최종 상태·발표 준비 기록 | 병합 `efb5bd9` |

각 커밋은 저장소의 `/-/commit/<해시>`에서 확인할 수 있다. 브랜치명은 병합 메시지에 남은 실제 이력을 기준으로 하며, 삭제된 원격 브랜치가 현재도 남아 있다고 보장하지 않는다.

## 커밋 캡처

![실제 로컬 Git 커밋·병합 이력](../evidence/wbs51/14-git-history.png)

이 이미지는 현재 저장소의 `git log --graph --oneline -24` 출력으로 만든 **로컬 Git 이력 캡처**다. GitLab 웹 UI 화면이나 리뷰 증빙으로 가장하지 않는다. GitLab 커밋 목록·MR의 리뷰어와 승인·병합 정보를 로그인한 화면에서 캡처하는 작업은 제출 전 남은 확인 항목이다.

```powershell
git log --graph --oneline -24
git log --merges --oneline -15
git remote -v
```

## 구현 과정에서 확인한 점

API 필터(`d3e9496`)와 화면 필터(`29b5dc8`)는 별도 구현이었다. 후속 UI 작업에서 검색·필터·URL·페이지네이션·자동 갱신을 함께 연결하고 브라우저 테스트를 추가했다. 기능별 API 테스트만으로 UI 완료를 판단하지 않고 실제 화면 경로까지 확인해야 한다는 사례다.

README의 기술적 배운 점은 코드·검증 이력을 기준으로 정리했다. 후속 사용자 요청으로 추가한 팀원별 회고는 비전공자 관점의 작성 초안이며 각 팀원이 확인한 실제 감정·기억의 기록으로 제시하지 않는다. 리뷰 의견이나 확인되지 않은 충돌 사례는 만들지 않았다. GitLab 웹 캡처는 사용자의 최종 이력 정리 의도에 맞춰 후속으로 보류하며 이번 작업은 로컬 커밋까지만 진행한다.
