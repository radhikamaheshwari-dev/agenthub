from django.test import TestCase
from django.contrib.auth import get_user_model
from django.test import TestCase
from rest_framework.test import APIClient

from company.models import Company
import ipaddress
from pathlib import Path
from urllib.parse import urlparse
from unittest.mock import patch, MagicMock


from django.test import override_settings
from scrapper.tasks import ingest_request

from django.conf import settings
from qdrant_client import models

from scrapper.services.qdrant import (
    get_qdrant_client,
    COLLECTION_NAME,
)
import hashlib


User = get_user_model()


class ScrapingRequestSecurityTests(TestCase):

    def setUp(self):
        self.company = Company.objects.create(
            name="Test Company",
            slug="test-company",
        )

        self.user = User.objects.create_user(
            email="scraper-test@example.com",
            password="testpassword123",
        )

        self.user.companies.add(self.company)
        self.user.current_company = self.company
        self.user.save(update_fields=["current_company"])

        self.client = APIClient()
        self.client.force_authenticate(user=self.user)

    def test_internal_url_is_rejected(self):
        response = self.client.post(
            "/api/v1/scrapper/scraping-request/create/",
            {
                "kind": "url",
                "upload_mode": "context",
                "url": "http://127.0.0.1",
            },
            format="json",
        )

        self.assertEqual(response.status_code, 400)
        self.assertIn("url", response.data["errors"])
        self.assertFalse(
            self.company.scrapper_scrapingrequest_records.exists()
        )

    @patch("scrapper.services.embeddings.generate_embeddings")
    @patch("scrapper.services.parser.validate_url")
    def test_successful_url_ingestion_stores_one_point_per_chunk(
        self,
        mock_validate_url,
        mock_generate_embeddings,
    ):
        url = "https://example.com/sample.html"

        fixture_path = (
            Path(__file__).parent
            / "services"
            / "tests"
            / "fixtures"
            / "sample.html"
        )

        html_content = fixture_path.read_bytes()

        mock_validate_url.return_value = (
            urlparse(url),
            [ipaddress.ip_address("93.184.216.34")],
        )

        mock_response = MagicMock()
        mock_response.status = 200
        mock_response.read.return_value = html_content
        mock_response.headers.get_content_charset.return_value = "utf-8"

        mock_connection = MagicMock()
        mock_connection.getresponse.return_value = mock_response

        mock_generate_embeddings.side_effect = lambda texts, task: [
            [0.01] * settings.EMBEDDING_DIM
            for _ in texts
        ]

        with patch(
            "scrapper.services.parser.PinnedHTTPSConnection",
            return_value=mock_connection,
        ):
            response = self.client.post(
                "/api/v1/scrapper/scraping-request/create/",
                {
                    "kind": "url",
                    "upload_mode": "context",
                    "url": url,
                },
                format="json",
            )

        self.assertEqual(response.status_code, 201)

        data = response.data["data"]

        self.assertEqual(data["status"], "ready")
        self.assertGreater(data["chunk_count"], 0)

        client = get_qdrant_client()

        result = client.count(
            collection_name=COLLECTION_NAME,
            count_filter=models.Filter(
                must=[
                    models.FieldCondition(
                        key="request_id",
                        match=models.MatchValue(value=data["id"]),
                    ),
                    models.FieldCondition(
                        key="kind",
                        match=models.MatchValue(value="chunk"),
                    ),
                ],
            ),
            exact=True,
        )

        self.assertEqual(
            result.count,
            data["chunk_count"],
        )
    
    @override_settings(
    CELERY_TASK_ALWAYS_EAGER=True,
    CELERY_TASK_EAGER_PROPAGATES=True,
    )
    @patch("scrapper.tasks.ScrapperService.process")
    def test_ingest_request_retries_after_temporary_failure(
        self,
        mock_process,
    ):
        from base.context import company_context
        from scrapper.models import ScrapingRequest

        with company_context(self.company):
            scraping_request = ScrapingRequest.objects.create(
                kind="url",
                upload_mode="memory",
                url="https://example.com",
            )

        mock_process.side_effect = [
            ConnectionError("Temporary connection failure"),
            None,
        ]

        result = ingest_request.apply(
            args=[
                str(scraping_request.pk),
                self.company.pk,
            ],
            throw=False,
        )

        self.assertTrue(result.successful())
        self.assertEqual(mock_process.call_count, 2)
    
    def test_unchanged_content_skips_embedding(self):
        from base.context import company_context
        from scrapper.models import ScrapingRequest
        from scrapper.services.scrapper_service import ScrapperService

        content = "AgentHub provides AI knowledge management."

        digest = hashlib.sha256(
            content.encode()
        ).hexdigest()

        with company_context(self.company):
            scraping_request = ScrapingRequest.objects.create(
                kind="url",
                upload_mode="memory",
                url="https://example.com",
                content_hash=digest,
            )

            service = ScrapperService()

            with patch.object(
                service.parser,
                "parse",
                return_value=("Example", content),
            ):
                with patch.object(service.embedder, "store") as mock_store:
                    service.process(scraping_request)

            scraping_request.refresh_from_db()

            self.assertEqual(
                scraping_request.status,
                ScrapingRequest.Status.READY,
            )

            mock_store.assert_not_called()