import json
from datetime import date
from pathlib import Path

from django.core.management.base import BaseCommand, CommandError

from careers.fixture_builder import build_alio_fixture


class Command(BaseCommand):
    help = "Validate the stored ALIO snapshot and build a deterministic submission fixture (no DB writes)."

    def add_arguments(self, parser):
        parser.add_argument("file", type=Path)
        parser.add_argument("--output", type=Path, required=True)
        parser.add_argument("--report", type=Path, required=True)
        parser.add_argument("--minimum", type=int, default=500)
        parser.add_argument("--as-of", type=date.fromisoformat)

    def handle(self, *args, **options):
        destinations = [options[name].resolve() for name in ("output", "report")]
        if len(set([options["file"].resolve(), *destinations])) != 3:
            raise CommandError("Input, fixture and report must be different files.")
        try:
            fixture, report = build_alio_fixture(
                options["file"], minimum=options["minimum"], as_of=options["as_of"],
            )
        except (OSError, ValueError, TypeError, OverflowError) as exc:
            # Never print input values, URLs, response bodies or exception chains.
            if isinstance(exc, (OSError, TypeError, OverflowError)):
                raise CommandError("Could not read or validate the snapshot.") from None
            raise CommandError(str(exc)) from None
        for path in destinations:
            path.parent.mkdir(parents=True, exist_ok=True)
        options["output"].write_text(fixture, encoding="utf-8", newline="\n")
        options["report"].write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8", newline="\n")
        self.stdout.write(self.style.SUCCESS(
            f"Built {report['fixture_count']} ALIO records; excluded {len(report['excluded_candidates'])} conservative candidates. No database writes."
        ))
