
from django.db import models

from base.models import BaseModel


class Company(BaseModel):
    name = models.CharField(max_length=150)

    slug = models.SlugField(
        max_length=150,
        unique=True
    )

    profile = models.TextField(
        blank=True
    )

    monthly_token_budget = models.PositiveIntegerField(
        null=True,
        blank=True
    )
    
    class Meta:
        permissions = [
            ("manage_company_users", "Can manage company users"),
        ]

    def __str__(self):
        return self.name