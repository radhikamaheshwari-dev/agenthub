
from django.conf import settings
from django.db import models

from base.models import BaseModel, CompanyBaseModel


class Session(CompanyBaseModel):
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="sessions",
    )
    title = models.CharField(
        max_length=255,
        blank=True,
    )

    def __str__(self):
        return self.title or f"Session {self.pk}"


class Conversation(BaseModel):
    class Role(models.TextChoices):
        USER = "user", "User"
        ASSISTANT = "assistant", "Assistant"

    session = models.ForeignKey(
        Session,
        on_delete=models.CASCADE,
        related_name="messages",
    )
    role = models.CharField(
        max_length=20,
        choices=Role.choices,
    )
    content = models.TextField()

    class Meta:
        ordering = ["created_at", "id"]

    def __str__(self):
        return f"{self.role} message in Session {self.session_id}"
