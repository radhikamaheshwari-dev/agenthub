
from pathlib import Path

from django.core.management.base import BaseCommand, CommandError

from company.services import CompanyService


class Command(BaseCommand):
    help = "Register a company with its first admin user"

    def add_arguments(self, parser):
        parser.add_argument(
            "name",
            type=str,
            help="Name of the company",
        )

        parser.add_argument(
            "--admin-email",
            required=True,
            type=str,
            help="Email address of the company admin",
        )

        parser.add_argument(
            "--profile-file",
            type=str,
            help="Path to a text file containing the company profile",
        )

    def handle(self, *args, **options):
        name = options["name"].strip()
        admin_email = options["admin_email"].strip()
        profile_file = options["profile_file"]

        if not name:
            raise CommandError("Company name is required.")

        profile = ""

        if profile_file:
            try:
                profile = Path(profile_file).read_text(
                    encoding="utf-8"
                )
            except OSError as error:
                raise CommandError(
                    f"Could not read profile file: {error}"
                ) from error

        try:
            company, admin_user, created = (
                CompanyService.get_or_create(
                    name=name,
                    admin_email=admin_email,
                    profile=profile,
                )
            )
        except Exception as error:
            raise CommandError(
                f"Company registration failed: {error}"
            ) from error

        if created:
            self.stdout.write(
                self.style.SUCCESS(
                    f"Created: {company.name}"
                )
            )
        else:
            self.stdout.write(
                self.style.WARNING(
                    f"Already existed: {company.name}"
                )
            )
