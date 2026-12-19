from django.contrib import admin, messages
from django.db import transaction

from scrapper.models import ScrapingRequest
from scrapper.tasks import queue_ingestion
from unfold.admin import ModelAdmin


@admin.action(description="Retry selected failed scraping requests")
def retry_failed_requests(modeladmin, request, queryset):
    queued = 0
    skipped = 0

    for scraping_request in queryset:
        if scraping_request.status != ScrapingRequest.Status.FAILED:
            skipped += 1
            continue

        if scraping_request.task_engine != ScrapingRequest.TaskEngine.CELERY:
            skipped += 1
            continue

        transaction.on_commit(
            lambda request_id=scraping_request.id,
                   company_id=scraping_request.company_id:
                queue_ingestion(request_id, company_id)
        )

        queued += 1

    if queued:
        messages.success(
            request,
            f"{queued} scraping request(s) queued for retry.",
        )

    if skipped:
        messages.warning(
            request,
            f"{skipped} request(s) skipped. Only failed Celery requests can be retried.",
        )


@admin.action(description="Process selected requests now (priority)")
def process_now(modeladmin, request, queryset):
    queued = 0

    for scraping_request in queryset:
        transaction.on_commit(
            lambda request_id=scraping_request.id,
                   company_id=scraping_request.company_id:
                queue_ingestion(
                    request_id,
                    company_id,
                    queue="priority",
                )
        )
        queued += 1

    if queued:
        messages.success(
            request,
            f"{queued} scraping request(s) queued for priority processing.",
        )


@admin.register(ScrapingRequest)
class ScrapingRequestAdmin(ModelAdmin):
    actions = [
        retry_failed_requests,
        process_now,
    ]