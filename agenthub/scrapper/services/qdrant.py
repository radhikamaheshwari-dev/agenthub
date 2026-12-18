
from django.conf import settings
from qdrant_client import QdrantClient, models


COLLECTION_NAME = "agenthub_knowledge"
VECTOR_SIZE = 768


def get_qdrant_client():
    url = getattr(
        settings,
        "QDRANT_URL",
        "http://localhost:6333",
    )

    return QdrantClient(url=url)


def create_knowledge_collection():
    client = get_qdrant_client()

    if not client.collection_exists(COLLECTION_NAME):
        client.create_collection(
            collection_name=COLLECTION_NAME,
            vectors_config=models.VectorParams(
                size=VECTOR_SIZE,
                distance=models.Distance.COSINE,
            ),
        )

    # Add an index for company-level filtering.
    client.create_payload_index(
        collection_name=COLLECTION_NAME,
        field_name="company_id",
        field_schema=models.PayloadSchemaType.INTEGER,
    )

    return client
