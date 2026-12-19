
from django.core.management.base import BaseCommand, CommandError

from company.models import Company
from scrapper.services.indexing import reindex_company as rebuild_index


class Command(BaseCommand):
    help = "Rebuild the Qdrant knowledge index for a company"

    def add_arguments(self, parser):
        parser.add_argument(
            "--company-slug",
            required=True,
            help="Slug of the company to re-index",
        )

    def handle(self, *args, **options):
        company_slug = options["company_slug"]

        company = Company.all_objects.filter(
            slug=company_slug,
            is_active=True,
        ).first()

        if company is None:
            raise CommandError(
                f"Active company '{company_slug}' was not found."
            )

        self.stdout.write(
            f"Re-indexing knowledge for {company.name}..."
        )

        try:
            count = rebuild_index(company)
        except Exception as error:
            raise CommandError(
                f"Re-indexing failed: {error}"
            ) from error

        self.stdout.write(
            self.style.SUCCESS(
                f"Successfully indexed {count} documents "
                f"for {company.name}."
            )
        )
