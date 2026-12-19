from django.db import models
from base.models import CompanyBaseModel
from chat.models import Session
import uuid


class KnowledgeDocument(CompanyBaseModel):
    title = models.CharField(max_length=255)
    content = models.TextField()
    source = models.CharField(max_length=500, blank=True)

    def __str__(self):
        return self.title


class ScrapingRequest(CompanyBaseModel):

    class Kind(models.TextChoices):
        URL = "url", "URL"
        SITE = "site", "Website"
        PDF = "pdf", "PDF"
        CSV = "csv", "CSV"
        TEXT = "text", "Pasted Text"

    class UploadMode(models.TextChoices):
        CONTEXT = "context", "Context"
        MEMORY = "memory", "Memory"
        TEMPORAL = "temporal", "Temporal"

    class Status(models.TextChoices):
        PENDING = "pending", "Pending"
        QUEUED = "queued", "Queued"
        PROCESSING = "processing", "Processing"
        READY = "ready", "Ready"
        FAILED = "failed", "Failed"

    class TaskEngine(models.TextChoices):
        CELERY = "celery", "Celery"
        KAFKA = "kafka", "Kafka"
        TEMPORAL = "temporal", "Temporal"

    kind = models.CharField(
        max_length=10,
        choices=Kind.choices,
    )

    upload_mode = models.CharField(
        max_length=10,
        choices=UploadMode.choices,
    )

    session = models.ForeignKey(
        Session,
        on_delete=models.CASCADE,
        null=True,
        blank=True,
        related_name="scraping_requests",
    )

    title = models.CharField(
        max_length=255,
        blank=True,
    )

    url = models.URLField(
        null=True,
        blank=True,
    )

    file = models.FileField(
        upload_to="scraping_requests/",
        null=True,
        blank=True,
    )

    raw_text = models.TextField(blank=True)

    status = models.CharField(
        max_length=12,
        choices=Status.choices,
        default=Status.PENDING,
    )

    current_task_id = models.CharField(
        max_length=200,
        blank=True,
    )

    task_engine = models.CharField(
        max_length=10,
        choices=TaskEngine.choices,
        blank=True,
    )

    error = models.TextField(blank=True)

    content_hash = models.CharField(
        max_length=64,
        blank=True,
    )

    chunk_count = models.PositiveIntegerField(default=0)

    last_ingested_at = models.DateTimeField(
        null=True,
        blank=True,
    )

    class Meta:
        indexes = [
            models.Index(
                fields=["company", "status"],
            ),
            models.Index(
                fields=["session"],
            ),
        ]

        permissions = [
            (
                "process_scrapingrequest",
                "Can run or retry ingestion",
            ),
        ]

    def __str__(self):
        return self.title or f"Scraping Request {self.pk}"

class Chunk(CompanyBaseModel):
    source = models.ForeignKey(
        ScrapingRequest,
        on_delete=models.CASCADE,
        related_name="chunks",
    )

    chunk_index = models.PositiveIntegerField()

    text = models.TextField()

    token_count = models.PositiveIntegerField(default=0)

    qdrant_point_id = models.UUIDField(
        unique=True,
        default=uuid.uuid4,
        editable=False,
    )

    class Meta:
        constraints = [
            models.UniqueConstraint(
                fields=["source", "chunk_index"],
                name="unique_source_chunk_index",
            ),
        ]

    def __str__(self):
        return f"{self.source_id} - Chunk {self.chunk_index}"
