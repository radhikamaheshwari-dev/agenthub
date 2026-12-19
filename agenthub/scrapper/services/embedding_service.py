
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

    def store(self, request, chunks):
        points = []

        for start in range(0, len(chunks), self.batch_size):
            batch = chunks[start:start + self.batch_size]

            vectors = generate_embeddings(
                batch,
                task="search_document",
            )

            for offset, (text, vector) in enumerate(
                zip(batch, vectors)
            ):
                chunk_index = start + offset

                point_id = str(
                    uuid.uuid5(
                        REQUEST_NS,
                        f"{request.id}:{chunk_index}",
                    )
                )

                points.append(
                    models.PointStruct(
                        id=point_id,
                        vector=vector,
                        payload={
                            "company_id": request.company_id,
                            "kind": "chunk",
                            "request_id": request.id,
                            "session_id": request.session_id,
                            "chunk_index": chunk_index,
                            "text": text,
                        },
                    )
                )

        if points:
            self.client.upsert(
                collection_name=COLLECTION_NAME,
                points=points,
                wait=True,
            )

        # Remove old chunks beyond the new chunk count.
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
                                gte=len(chunks),
                            ),
                        ),
                    ],
                ),
            ),
            wait=True,
        )

        return len(points)
