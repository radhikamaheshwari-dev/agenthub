from rest_framework.views import APIView
from rest_framework.generics import ListAPIView
from rest_framework.permissions import IsAuthenticated
from rest_framework.parsers import (
    JSONParser,
    FormParser,
    MultiPartParser,
)
from rest_framework.response import Response
from rest_framework import status
from django.db import transaction
from django.shortcuts import get_object_or_404

from base.permissions import HasCompanyAccess
from base.context import company_context

from scrapper.models import ScrapingRequest
from scrapper.tasks import queue_ingestion
from scrapper.api.serializers import (
    ScrapingRequestSerializer,
    ScrapingRequestCreateSerializer,
)
from scrapper.services.scrapper_service import ScrapperService


class ScrapingRequestCreateView(APIView):

    permission_classes = [
        IsAuthenticated,
        HasCompanyAccess,
    ]

    parser_classes = [
        JSONParser,
        FormParser,
        MultiPartParser,
    ]

    def post(self, request):

        serializer = ScrapingRequestCreateSerializer(
            data=request.data
        )

        serializer.is_valid(raise_exception=True)

        with company_context(request.user.current_company):

            scraping_request = serializer.save()

            # Queue ingestion for the Celery worker after the django request commits to db.
            transaction.on_commit(
                lambda: queue_ingestion(
                    scraping_request.id,
                    scraping_request.company_id,
                )
            )

            output = ScrapingRequestSerializer(
                scraping_request
            )

            return Response(
                {
                    "success": True,
                    "message": "Scraping request queued successfully.",
                    "data": output.data,
                },
                status=status.HTTP_202_ACCEPTED,
            )


class ScrapingRequestListView(ListAPIView):

    serializer_class = ScrapingRequestSerializer

    permission_classes = [
        IsAuthenticated,
        HasCompanyAccess,
    ]

    def get_queryset(self):
        return (
            ScrapingRequest.all_objects
            .filter(
                company=self.request.user.current_company
            )
            .order_by("-created_at", "-pk")
        )

class ScrapingRequestRetryView(APIView):

    permission_classes = [
        IsAuthenticated,
        HasCompanyAccess,
    ]

    def post(self, request, pk):

        with company_context(request.user.current_company):

            scraping_request = get_object_or_404(
                ScrapingRequest,
                pk=pk,
            )

            if scraping_request.status != ScrapingRequest.Status.FAILED:
                return Response(
                    {
                        "success": False,
                        "message": "Only failed requests can be retried.",
                    },
                    status=status.HTTP_400_BAD_REQUEST,
                )

            if scraping_request.task_engine != ScrapingRequest.TaskEngine.CELERY:
                return Response(
                    {
                        "success": False,
                        "message": "Retry is not supported for this task engine yet.",
                    },
                    status=status.HTTP_400_BAD_REQUEST,
                )

            transaction.on_commit(
                lambda: queue_ingestion(
                    scraping_request.id,
                    scraping_request.company_id,
                )
            )

            return Response(
                {
                    "success": True,
                    "message": "Scraping request queued for retry.",
                    "data": ScrapingRequestSerializer(
                        scraping_request
                    ).data,
                },
                status=status.HTTP_202_ACCEPTED,
            )