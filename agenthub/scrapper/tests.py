from django.test import TestCase

# Create your tests here.

from django.contrib.auth import get_user_model
from django.test import TestCase
from rest_framework.test import APIClient

from company.models import Company
from base.context import company_context
import ipaddress
from pathlib import Path
from urllib.parse import urlparse
from unittest.mock import patch, MagicMock

from django.conf import settings
from qdrant_client import models
from scrapper.models import Chunk

from scrapper.services.qdrant import (
    get_qdrant_client,
    COLLECTION_NAME,
)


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

        # Verify PostgreSQL Chunk records.
        database_chunks = Chunk.all_objects.filter(
            source_id=data["id"],
        ).order_by("chunk_index")

        self.assertEqual(
            database_chunks.count(),
            data["chunk_count"],
        )

        for chunk in database_chunks:
            self.assertTrue(chunk.text)
            self.assertGreater(chunk.token_count, 0)
            self.assertIsNotNone(chunk.qdrant_point_id)

        # Verify Qdrant points.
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

        # Verify PostgreSQL IDs match the actual Qdrant point IDs.
        qdrant_points, _ = client.scroll(
            collection_name=COLLECTION_NAME,
            scroll_filter=models.Filter(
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
            limit=data["chunk_count"],
            with_payload=True,
            with_vectors=False,
        )

        qdrant_ids = {
            str(point.id)
            for point in qdrant_points
        }

        database_ids = {
            str(chunk.qdrant_point_id)
            for chunk in database_chunks
        }

        self.assertEqual(database_ids, qdrant_ids)

    

    def test_deleting_chunk_removes_qdrant_point(self):
        import uuid

        from scrapper.models import Chunk, ScrapingRequest
        from scrapper.services.qdrant import (
            COLLECTION_NAME,
            get_qdrant_client,
        )
        from qdrant_client import models

        with company_context(self.company):
            request = ScrapingRequest.objects.create(
                kind=ScrapingRequest.Kind.TEXT,
                upload_mode=ScrapingRequest.UploadMode.CONTEXT,
                raw_text="Test content",
            )

            point_id = uuid.uuid4()

            client = get_qdrant_client()

            client.upsert(
                collection_name=COLLECTION_NAME,
                points=[
                    models.PointStruct(
                        id=str(point_id),
                        vector=[0.01] * settings.EMBEDDING_DIM,
                        payload={
                            "company_id": request.company_id,
                            "kind": "chunk",
                            "request_id": request.id,
                            "chunk_index": 0,
                            "text": "Test content",
                        },
                    )
                ],
                wait=True,
            )

            chunk = Chunk.objects.create(
                source=request,
                chunk_index=0,
                text="Test content",
                token_count=2,
                qdrant_point_id=point_id,
            )

            Chunk.all_objects.filter(pk=chunk.pk).delete()

            result = client.retrieve(
                collection_name=COLLECTION_NAME,
                ids=[str(point_id)],
            )

            self.assertEqual(result, [])


