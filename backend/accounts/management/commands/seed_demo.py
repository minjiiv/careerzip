"""발표 시연용 계정과 가상 기록을 만든다.

어느 컴퓨터에서든 같은 계정으로 로그인해 시연할 수 있게 한다.
다시 실행하면 시연 계정의 기록만 지우고 새로 만든다. 다른 사용자와 공고는 건드리지 않는다.
--if-missing을 붙이면 시연 계정이 이미 있을 때 아무것도 바꾸지 않는다(배포 서버가 켜질 때 사용).
날짜는 실행한 날을 기준으로 잡아 마감일·전형 일정이 늘 앞으로 다가오는 것처럼 보이게 한다.
"""

from datetime import datetime, time, timedelta

from django.contrib.auth import get_user_model
from django.core.management.base import BaseCommand
from django.db import transaction
from django.utils import timezone

from applications.models import Application, Essay, InterviewNote, StageRecord
from experiences.models import Experience, ExperienceAnalysis

DEMO_USERNAME = "demo"
DEMO_PASSWORD = "careerzip2026!"


class Command(BaseCommand):
    help = "발표 시연용 계정(demo)과 가상 경험·지원 기록을 만들거나 초기화합니다."

    def add_arguments(self, parser):
        parser.add_argument(
            "--if-missing", action="store_true",
            help="시연 계정이 이미 있으면 그대로 둡니다.",
        )

    @transaction.atomic
    def handle(self, *args, **options):
        User = get_user_model()
        if options["if_missing"] and User.objects.filter(username=DEMO_USERNAME).exists():
            self.stdout.write("시연 계정이 이미 있어 그대로 둡니다.")
            return
        today = timezone.localdate()

        def day(offset):
            return today + timedelta(days=offset)

        def at(offset, hour):
            return timezone.make_aware(datetime.combine(day(offset), time(hour)))

        User.objects.filter(username=DEMO_USERNAME).delete()
        user = User.objects.create_user(
            username=DEMO_USERNAME,
            password=DEMO_PASSWORD,
            major="컴퓨터공학",
            target_role="백엔드 개발자",
            goal="공공기관 IT 직무 최종 합격",
            skills=["Python", "Django", "Vue", "SQL"],
            certificates=["정보처리기사"],
        )

        project = Experience.objects.create(
            owner=user,
            category="project",
            title="[시연] 취업 준비 기록 웹 서비스 개발",
            organization="SSAFY",
            role="프런트엔드 개발",
            started_on=day(-30),
            ended_on=day(-2),
            description="3인 팀으로 경험·지원 기록을 관리하는 웹 서비스를 만들었다. Vue 화면과 Django API 연동을 맡았다.",
            outcomes="필수 기능 화면 10여 개 구현, 로그인 가드와 CSRF 처리로 인증 오류 제거",
            keywords=["Vue", "Django", "협업"],
        )
        ExperienceAnalysis.objects.create(
            experience=project,
            situation="팀원마다 API 응답 형식을 다르게 이해해 화면 연동이 자주 깨졌다.",
            task="프런트엔드 담당으로서 연동 오류를 줄이고 일정 안에 필수 화면을 끝내야 했다.",
            action="API 호출을 한 파일로 모으고 공통 오류 처리를 만든 뒤, 응답 형식을 팀 문서로 정리해 공유했다.",
            result="연동 오류가 크게 줄었고 계획보다 앞서 필수 화면을 완성했다.",
            competency_tags=["협업", "문제 해결"],
            strengths=["공통 구조를 먼저 설계해 반복 오류를 줄임"],
            gaps=["성능 측정 수치가 부족함"],
        )

        intern = Experience.objects.create(
            owner=user,
            category="internship",
            title="[시연] 지자체 정보화 부서 행정 인턴",
            organization="가상시청 정보통신과",
            role="업무 지원",
            started_on=day(-200),
            ended_on=day(-140),
            description="민원 데이터 정리와 내부 시스템 사용 안내를 지원했다.",
            outcomes="엑셀 수작업 보고서를 자동화해 주간 작업 시간을 줄임",
            keywords=["데이터 정리", "자동화"],
        )
        ExperienceAnalysis.objects.create(
            experience=intern,
            situation="매주 민원 통계를 손으로 집계해 보고서 작성에 반나절이 걸렸다.",
            task="담당 주무관을 도와 보고서 작성 시간을 줄여야 했다.",
            action="집계 기준을 정리하고 엑셀 함수와 간단한 Python 스크립트로 집계를 자동화했다.",
            result="보고서 작성 시간이 반나절에서 1시간 안쪽으로 줄었다.",
            competency_tags=["문제 해결", "책임감"],
            strengths=["현업의 불편을 직접 찾아 개선함"],
            gaps=["자동화 이후 유지보수 방법을 문서화하지 못함"],
        )

        club = Experience.objects.create(
            owner=user,
            category="club",
            title="[시연] 알고리즘 스터디 운영",
            organization="교내 개발 동아리",
            role="스터디장",
            started_on=day(-400),
            ended_on=day(-250),
            description="6명이 참여하는 주 2회 알고리즘 스터디를 운영했다.",
            outcomes="한 학기 동안 이탈 없이 운영, 참여자 전원 코딩 테스트 응시",
            keywords=["리더십", "알고리즘"],
        )
        Experience.objects.create(
            owner=user,
            category="volunteer",
            title="[시연] 지역 어르신 디지털 교육 봉사",
            organization="가상구 복지관",
            role="강사 보조",
            started_on=day(-120),
            ended_on=day(-90),
            description="스마트폰 기본 사용법과 키오스크 이용 방법을 안내했다.",
            keywords=["소통", "공공서비스"],
        )

        public = Application.objects.create(
            owner=user,
            company="[시연] 가상정보진흥원",
            role="전산직(정보시스템 운영)",
            deadline=day(-10),
            status=Application.Status.INTERVIEW,
            values="국민 중심, 혁신, 신뢰",
        )
        StageRecord.objects.create(
            application=public, stage=StageRecord.Stage.DOCUMENT,
            scheduled_at=at(-7, 10), outcome=StageRecord.Outcome.PASS, memo="자소서 4문항 제출",
        )
        StageRecord.objects.create(
            application=public, stage=StageRecord.Stage.WRITTEN,
            scheduled_at=at(-3, 9), outcome=StageRecord.Outcome.PASS, memo="NCS 직업기초·전공(전산)",
        )
        StageRecord.objects.create(
            application=public, stage=StageRecord.Stage.INTERVIEW,
            scheduled_at=at(4, 14), memo="직무 PT 면접 + 인성 면접",
        )
        essay = Essay.objects.create(
            application=public,
            question="공동의 목표를 위해 협업했던 경험과 본인의 역할을 기술해 주십시오.",
            draft=(
                "SSAFY 프로젝트에서 팀원마다 API 응답 형식을 다르게 이해해 화면 연동이 자주 깨졌습니다. "
                "저는 API 호출을 한곳으로 모으고 공통 오류 처리를 만든 뒤 응답 형식을 문서로 정리해 공유했습니다. "
                "그 결과 연동 오류가 줄었고 필수 화면을 일정보다 먼저 완성했습니다."
            ),
        )
        essay.experiences.add(project, intern)
        InterviewNote.objects.create(
            application=public,
            interview_date=day(-20),
            actual_questions="모의 면접: 정보시스템 장애가 났을 때 어떻게 대응하겠습니까?",
            answers="원인 파악보다 서비스 복구를 먼저 하고, 이후 원인과 재발 방지책을 보고하겠다고 답함",
            strengths="경험을 근거로 구체적으로 답함",
            improvements="답변이 길어짐. 1분 안에 결론부터 말하기",
        )

        startup = Application.objects.create(
            owner=user,
            company="[시연] 가상테크",
            role="주니어 백엔드 개발자",
            deadline=day(-5),
            status=Application.Status.DOCUMENT,
            values="빠른 실행, 주도성",
        )
        StageRecord.objects.create(
            application=startup, stage=StageRecord.Stage.DOCUMENT,
            scheduled_at=at(2, 18), memo="서류 결과 발표 예정",
        )

        Application.objects.create(
            owner=user,
            company="[시연] 가상공사",
            role="IT 일반직",
            deadline=day(9),
            status=Application.Status.PLANNED,
            values="안전, 공정, 상생",
        )

        self.stdout.write(self.style.SUCCESS(
            f"시연 계정을 준비했습니다. 아이디: {DEMO_USERNAME} / 비밀번호: {DEMO_PASSWORD}"
        ))
