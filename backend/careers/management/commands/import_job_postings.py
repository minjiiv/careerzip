import json
from pathlib import Path

from django.core.exceptions import ValidationError
from django.core.management.base import BaseCommand, CommandError
from django.db import transaction
from django.utils.encoding import iri_to_uri

from careers.models import JobPosting


class Command(BaseCommand):
    help = "Import normalized job postings and verify the number of unique records."

    def add_arguments(self, parser):
        parser.add_argument("file", type=Path)
        parser.add_argument("--source")
        parser.add_argument("--minimum", type=int, default=500)

    def handle(self, *args, **options):
        if options["minimum"] < 1:
            raise CommandError("--minimum must be at least 1.")
        try:
            rows = json.loads(options["file"].read_text(encoding="utf-8"))
        except (OSError, ValueError) as exc:
            raise CommandError(str(exc)) from exc
        if not isinstance(rows, list):
            raise CommandError("Expected a JSON array of normalized postings.")

        fields = [field.name for field in JobPosting._meta.fields if field.editable and not field.primary_key]
        postings = {}
        for index, row in enumerate(rows, start=1):
            if not isinstance(row, dict):
                raise CommandError(f"Row {index}: expected a JSON object.")
            if options["source"] and row.get("source") != options["source"]:
                continue
            if row.keys() - set(fields):
                raise CommandError(f"Row {index}: unexpected fields.")
            try:
                posting = JobPosting(**row)
                if isinstance(posting.source_url, str):
                    posting.source_url = iri_to_uri(posting.source_url.strip())
                posting.full_clean(validate_unique=False, validate_constraints=False)
                if not posting.source_url or not posting.open_date or not posting.deadline:
                    raise ValidationError("Source URL and both dates are required.")
                if posting.open_date > posting.deadline:
                    raise ValidationError("Opening date must precede or equal deadline.")
                if not isinstance(posting.keywords, list) or not all(
                    isinstance(keyword, str) for keyword in posting.keywords
                ):
                    raise ValidationError("Keywords must be a list of strings.")
            except (TypeError, ValidationError) as exc:
                raise CommandError(f"Row {index}: {exc}") from exc
            key = (posting.source, posting.provider_id)
            if key in postings:
                raise CommandError(f"Row {index}: duplicate posting {key}.")
            postings[key] = posting

        if len(postings) < options["minimum"]:
            raise CommandError(f"Found {len(postings)} unique postings, expected {options['minimum']}.")

        with transaction.atomic():
            JobPosting.objects.bulk_create(
                postings.values(),
                update_conflicts=True,
                unique_fields=["source", "provider_id"],
                update_fields=[field for field in fields if field not in ("source", "provider_id")],
            )
        self.stdout.write(self.style.SUCCESS(f"Imported {len(postings)} unique job postings."))
