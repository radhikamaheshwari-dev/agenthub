
import hashlib

from django.utils import timezone

from scrapper.models import ScrapingRequest
from scrapper.services.parser import ParserService
from scrapper.services.chunking import ChunkingService
from scrapper.services.embedding_service import EmbeddingService


class ScrapperService:

    def __init__(self, parser=None, chunker=None, embedder=None):
        self.parser = parser or ParserService()
        self.chunker = chunker or ChunkingService(
            size=400,
            overlap=60,
        )
        self.embedder = embedder or EmbeddingService()

    def _mark(self, request, status, error=""):
        request.status = status
        request.error = error

        if status == ScrapingRequest.Status.READY:
            request.last_ingested_at = timezone.now()

        request.save(
            update_fields=[
                "status",
                "error",
                "last_ingested_at",
            ]
        )

    def process(self, request):
        self._mark(
            request,
            ScrapingRequest.Status.PROCESSING,
        )

        try:
            title, text = self.parser.parse(request)

            digest = hashlib.sha256(
                text.encode()
            ).hexdigest()

            if digest == request.content_hash:
                self._mark(
                    request,
                    ScrapingRequest.Status.READY,
                )
                return

            chunks = self.chunker.split(text)

            self.embedder.store(request, chunks)

            request.title = title
            request.content_hash = digest
            request.chunk_count = len(chunks)

            request.save(
                update_fields=[
                    "title",
                    "content_hash",
                    "chunk_count",
                ]
            )

            self._mark(
                request,
                ScrapingRequest.Status.READY,
            )

        except Exception as exc:
            self._mark(
                request,
                ScrapingRequest.Status.FAILED,
                error=str(exc),
            )
            raise
