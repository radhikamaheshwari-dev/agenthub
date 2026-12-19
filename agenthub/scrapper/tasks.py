
from celery import shared_task
import uuid

from base.context import company_context
from company.models import Company

from scrapper.models import ScrapingRequest
from scrapper.services.scrapper_service import ScrapperService


@shared_task(autoretry_for=(Exception,),retry_backoff=True,max_retries=5,)
def ingest_request(request_id, company_id):
    company = Company.objects.get(pk=company_id)

    with company_context(company):
        scraping_request = ScrapingRequest.objects.get(
            pk=request_id
        )

        ScrapperService().process(scraping_request)

    return str(request_id)

@shared_task
def reingest_active_urls():
    requests = ScrapingRequest.all_objects.filter(
        is_active=True,
        kind="url",
    ).values_list("id", "company_id")

    queued_count = 0

    for request_id, company_id in requests.iterator():
        queue_ingestion(request_id, company_id)
        queued_count += 1

    return queued_count

def queue_ingestion(request_id, company_id, queue="ingest"):
    company = Company.objects.get(pk=company_id)

    with company_context(company):
        scraping_request = ScrapingRequest.objects.get(
            pk=request_id
        )

        task_id = str(uuid.uuid4())

        scraping_request.current_task_id = task_id
        scraping_request.task_engine = ScrapingRequest.TaskEngine.CELERY
        scraping_request.status = ScrapingRequest.Status.PENDING

        scraping_request.save(
            update_fields=[
                "current_task_id",
                "task_engine",
                "status",
            ]
        )

        ingest_request.apply_async(
            args=[str(request_id), company_id],
            task_id=task_id,
            queue=queue,
        )

    return task_id