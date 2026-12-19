
from django.contrib.auth import get_user_model
from django.core.management.base import BaseCommand, CommandError
from django.db import transaction

from base.context import company_context
from company.models import Company
from chat.models import Session, Conversation


User = get_user_model()


class Command(BaseCommand):
    help = "Seed demo chat data for a company"

    def add_arguments(self, parser):
        parser.add_argument("--company-slug", required=True)
        parser.add_argument("--user-email", required=True)

    def handle(self, *args, **options):
        company_slug = options["company_slug"]
        user_email = options["user_email"]

        company = Company.all_objects.filter(
            slug=company_slug,
            is_active=True,
        ).first()

        if company is None:
            raise CommandError("Active company not found.")

        user = User.objects.filter(email=user_email).first()

        if user is None:
            raise CommandError("User not found.")

        if not user.companies.filter(pk=company.pk).exists():
            raise CommandError(
                "This user does not belong to the selected company."
            )

        with transaction.atomic():
            with company_context(company):

                session, session_created = Session.objects.get_or_create(
                    company=company,
                    user=user,
                    title="Demo Support Conversation",
                    defaults={
                        "created_by": user,
                        "updated_by": user,
                    },
                )

                messages = [
                    (
                        Conversation.Role.USER,
                        "Hello, I need help understanding AgentHub.",
                    ),
                    (
                        Conversation.Role.ASSISTANT,
                        "Welcome to AgentHub! I can help you with your questions.",
                    ),
                ]

                for role, content in messages:
                    Conversation.objects.get_or_create(
                        session=session,
                        role=role,
                        content=content,
                        defaults={
                            "created_by": user,
                            "updated_by": user,
                        },
                    )

        self.stdout.write(
            self.style.SUCCESS(
                f"Demo data seeded for {company.name}."
            )
        )
        self.stdout.write(f"Session ID: {session.pk}")
        self.stdout.write(
            f"Session {'created' if session_created else 'already existed'}."
        )
