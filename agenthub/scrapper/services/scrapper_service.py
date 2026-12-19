
import hashlib
import uuid

from django.utils import timezone

from scrapper.models import ScrapingRequest, Chunk
from scrapper.services.parser import ParserService
from scrapper.services.chunking import ChunkingService
from scrapper.services.embedding_service import EmbeddingService


REQUEST_NS = uuid.UUID("12345678-1234-5678-1234-567812345678")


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

            # Save chunks in PostgreSQL before generating embeddings.
            chunk_records = []

            for chunk_index, chunk_text in enumerate(chunks):
                point_id = uuid.uuid5(
                    REQUEST_NS,
                    f"{request.id}:{chunk_index}",
                )

                chunk_record, _ = Chunk.objects.update_or_create(
                    source=request,
                    chunk_index=chunk_index,
                    defaults={
                        "text": chunk_text,
                        "token_count": len(chunk_text.split()),
                        "qdrant_point_id": point_id,
                    },
                )

                chunk_records.append(chunk_record)

            # Physically delete obsolete rows.
            # This also triggers the post_delete Qdrant cleanup signal.
            Chunk.objects.filter(
                source=request,
                chunk_index__gte=len(chunks),
            ).delete()

            # Generate and store embeddings using the saved chunk records.
            self.embedder.store(request, chunk_records)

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
