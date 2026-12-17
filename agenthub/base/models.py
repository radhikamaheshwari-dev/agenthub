
from django.conf import settings
from django.db import models
from django.core.exceptions import ValidationError
from django.utils import timezone

from .managers import ActiveManager, CompanyManager
from .context import get_current_company


class BaseModel(models.Model):
    is_active = models.BooleanField(default=True)

    created_at = models.DateTimeField(auto_now_add=True)
    created_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="%(app_label)s_%(class)s_created",
    )

    updated_at = models.DateTimeField(auto_now=True)
    updated_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="%(app_label)s_%(class)s_updated",
    )

    objects = ActiveManager()
    all_objects = models.Manager()

    class Meta:
        abstract = True

    def delete(self, using=None, keep_parents=False):
        """
        Soft delete: keep the database row but mark it inactive.
        """
        using = using or self._state.db

        if self.pk is None:
            return (0, {})

        now = timezone.now()

        updated = (
            type(self).all_objects.using(using)
            .filter(pk=self.pk)
            .update(is_active=False, updated_at=now)
        )

        self.is_active = False
        self.updated_at = now

        return (
            updated,
            {self._meta.label: updated} if updated else {},
        )


class CompanyBaseModel(BaseModel):
    company = models.ForeignKey(
        "company.Company",
        on_delete=models.CASCADE,
        related_name="%(app_label)s_%(class)s_records",
    )

    objects = CompanyManager()
    all_objects = models.Manager()

    class Meta:
        abstract = True

    def save(self, *args, **kwargs):
        current_company = get_current_company()

        if self.company_id is None:
            if current_company is None:
                raise ValidationError(
                    "A company must be selected before saving this record."
                )

            self.company = current_company

        elif current_company is not None:
            if self.company_id != current_company.pk:
                raise ValidationError(
                    "You cannot save a record for a different company "
                    "than the currently selected company."
                )

        if kwargs.get("update_fields") is not None:
            kwargs["update_fields"] = set(kwargs["update_fields"]) | {"company"}

        super().save(*args, **kwargs)

