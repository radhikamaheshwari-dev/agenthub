
import uuid

from django.conf import settings
from qdrant_client import models

from scrapper.services.embeddings import generate_embeddings
from scrapper.services.qdrant import COLLECTION_NAME, get_qdrant_client


# Namespace used to generate stable Qdrant point IDs.
REQUEST_NS = uuid.UUID("12345678-1234-5678-1234-567812345678")


class EmbeddingService:

    def __init__(self, batch_size=32):
        self.batch_size = batch_size
        self.client = get_qdrant_client()

    
    def store(self, request, chunk_records):
        points = []

        for start in range(0, len(chunk_records), self.batch_size):
            batch_records = chunk_records[start:start + self.batch_size]

            batch_texts = [
                chunk_record.text
                for chunk_record in batch_records
            ]

            vectors = generate_embeddings(
                batch_texts,
                task="search_document",
            )

            for chunk_record, vector in zip(batch_records, vectors):
                points.append(
                    models.PointStruct(
                        id=str(chunk_record.qdrant_point_id),
                        vector=vector,
                        payload={
                            "company_id": request.company_id,
                            "kind": "chunk",
                            "request_id": request.id,
                            "session_id": request.session_id,
                            "chunk_index": chunk_record.chunk_index,
                            "text": chunk_record.text,
                        },
                    )
                )

        if points:
            self.client.upsert(
                collection_name=COLLECTION_NAME,
                points=points,
                wait=True,
            )

        # Remove old Qdrant points beyond the new chunk count.
        self.client.delete(
            collection_name=COLLECTION_NAME,
            points_selector=models.FilterSelector(
                filter=models.Filter(
                    must=[
                        models.FieldCondition(
                            key="company_id",
                            match=models.MatchValue(
                                value=request.company_id,
                            ),
                        ),
                        models.FieldCondition(
                            key="request_id",
                            match=models.MatchValue(
                                value=request.id,
                            ),
                        ),
                        models.FieldCondition(
                            key="kind",
                            match=models.MatchValue(
                                value="chunk",
                            ),
                        ),
                        models.FieldCondition(
                            key="chunk_index",
                            range=models.Range(
                                gte=len(chunk_records),
                            ),
                        ),
                    ],
                ),
            ),
            wait=True,
        )

        return len(points)
