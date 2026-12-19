
from django.contrib.auth import get_user_model
from django.db import transaction
from django.utils.text import slugify

from base.context import company_context
from company.models import Company


User = get_user_model()


class CompanyService:

    @staticmethod
    @transaction.atomic
    def get_or_create(name, admin_email, profile=""):
        slug = slugify(name)

        company, created = Company.all_objects.get_or_create(
            slug=slug,
            defaults={
                "name": name,
                "profile": profile,
            },
        )

        if not created:
            return company, None, False

        admin_user = CompanyService.add_admin(
            company,
            admin_email,
        )

        return company, admin_user, True

    @staticmethod
    @transaction.atomic
    def add_admin(company, email):
        user, created = User.objects.get_or_create(
            email=email,
            defaults={
                "is_staff": True,
                "is_superuser": False,
            },
        )

        if created:
            user.set_unusable_password()
            user.save(update_fields=["password"])
        elif not user.is_staff:
            user.is_staff = True
            user.save(update_fields=["is_staff"])

        with company_context(company):
            user.companies.add(company)

            if user.current_company_id is None:
                user.current_company = company
                user.save(update_fields=["current_company"])

        return user
