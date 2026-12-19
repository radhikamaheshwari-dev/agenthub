
from django.conf import settings
from qdrant_client import QdrantClient, models


COLLECTION_NAME = "agenthub_knowledge"


def get_qdrant_client():
    url = getattr(
        settings,
        "QDRANT_URL",
        "http://localhost:6333",
    )

    return QdrantClient(url=url)


def create_knowledge_collection():
    client = get_qdrant_client()

    collection_created = False
    indexes_created = []

    if not client.collection_exists(COLLECTION_NAME):
        client.create_collection(
            collection_name=COLLECTION_NAME,
            vectors_config=models.VectorParams(
                size=settings.EMBEDDING_DIM,
                distance=models.Distance.COSINE,
            ),
        )
        collection_created = True

    collection = client.get_collection(COLLECTION_NAME)
    existing_indexes = collection.payload_schema or {}

    required_indexes = {
        "company_id": models.PayloadSchemaType.INTEGER,
        "kind": models.PayloadSchemaType.KEYWORD,
        "request_id": models.PayloadSchemaType.INTEGER,
    }

    for field_name, field_schema in required_indexes.items():
        if field_name not in existing_indexes:
            client.create_payload_index(
                collection_name=COLLECTION_NAME,
                field_name=field_name,
                field_schema=field_schema,
            )
            indexes_created.append(field_name)

    return client, collection_created, indexes_created
