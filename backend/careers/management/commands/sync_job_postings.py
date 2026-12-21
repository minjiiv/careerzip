from datetime import datetime, time, timedelta
from time import sleep

from django.conf import settings
from django.core.management.base import BaseCommand, CommandError
from django.db import OperationalError, connections
from django.utils import timezone

from careers.sync import KOREA, PostingSyncError, sync_alio


RETRY_SECONDS = 300


class Command(BaseCommand):
    help = "Sync ongoing ALIO postings once per Korean calendar day."
    requires_migrations_checks = True

    def add_arguments(self, parser):
        mode = parser.add_mutually_exclusive_group()
        mode.add_argument("--watch", action="store_true", help="Keep syncing at midnight KST and retry failures.")
        mode.add_argument("--force", action="store_true", help="Run once even if today's sync succeeded.")

    def handle(self, *args, **options):
        if not settings.DATA_GO_KR_API_KEY:
            raise CommandError("루트 .env에 DATA_GO_KR_API_KEY를 설정하세요.")
        if options["watch"]:
            self.stdout.write("잡알리오 자동 갱신을 시작합니다. 한국 시간 자정에 동기화합니다.")
        try:
            while True:
                self.sync_once(force=options["force"], watch=options["watch"])
                if not options["watch"]:
                    return
                connections.close_all()
                now = timezone.localtime(timezone.now(), KOREA)
                midnight = datetime.combine(now.date() + timedelta(days=1), time.min, tzinfo=KOREA)
                sleep(min(RETRY_SECONDS, (midnight - now).total_seconds()))
        except KeyboardInterrupt:
            self.stdout.write("잡알리오 자동 갱신을 종료합니다.")

    def sync_once(self, *, force, watch):
        try:
            count = sync_alio(settings.DATA_GO_KR_API_KEY, force=force)
        except (PostingSyncError, OperationalError) as exc:
            message = str(exc) if isinstance(exc, PostingSyncError) else "DB에 접근하지 못했습니다. 마이그레이션과 DB 연결을 확인하세요."
            if not watch:
                raise CommandError(message) from None
            self.stderr.write(f"{message} 5분 이내에 재시도합니다.")
            return
        if count is not None:
            self.stdout.write(self.style.SUCCESS(f"잡알리오 접수 중 공고 {count}건을 동기화했습니다."))
        elif not watch:
            self.stdout.write("오늘 동기화가 완료됐거나 다른 수집 작업이 진행 중입니다.")
