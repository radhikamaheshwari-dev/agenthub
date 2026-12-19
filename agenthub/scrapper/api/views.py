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

from base.permissions import HasCompanyAccess
from base.context import company_context

from scrapper.models import ScrapingRequest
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

        # Establish company context after authentication.
        with company_context(request.user.current_company):

            scraping_request = serializer.save()

            try:
                # Run the ingestion pipeline immediately.
                ScrapperService().process(scraping_request)

            except Exception:
                output = ScrapingRequestSerializer(
                    scraping_request
                )

                return Response(
                    {
                        "success": False,
                        "message": "Scraping request processing failed.",
                        "data": output.data,
                    },
                    status=status.HTTP_500_INTERNAL_SERVER_ERROR,
                )

            output = ScrapingRequestSerializer(
                scraping_request
            )

            return Response(
                {
                    "success": True,
                    "message": "Scraping request processed successfully.",
                    "data": output.data,
                },
                status=status.HTTP_201_CREATED,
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