
from django.db import models

from .context import get_current_company


class ActiveManager(models.Manager):
    def get_queryset(self):
        return super().get_queryset().filter(is_active=True)


class CompanyManager(ActiveManager):
    def get_queryset(self):
        queryset = super().get_queryset()
        company = get_current_company()

        if company is None:
            return queryset.none()

        return queryset.filter(company=company)
