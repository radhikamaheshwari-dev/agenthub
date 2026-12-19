
from qdrant_client import models

from scrapper.services.embeddings import generate_embedding
from scrapper.services.qdrant import (
    COLLECTION_NAME,
    get_qdrant_client,
)
from base.context import company_context
from scrapper.models import KnowledgeDocument

def index_document(document):
    """
    Generate an embedding and store one KnowledgeDocument in Qdrant.
    """

    if not document.company_id:
        raise ValueError("Document must belong to a company.")

    vector = generate_embedding(
        document.content,
        task="search_document",
    )

    client = get_qdrant_client()

    point = models.PointStruct(
        id=document.pk,
        vector=vector,
        payload={
            "company_id": document.company_id,
            "document_id": document.pk,
            "title": document.title,
            "content": document.content,
            "source": document.source,
        },
    )

    client.upsert(
        collection_name=COLLECTION_NAME,
        points=[point],
        wait=True,
    )

    return document.pk

def reindex_company(company):
    """
    Rebuild the Qdrant knowledge index for one company.
    """

    client = get_qdrant_client()

    # Fetch only active documents belonging to this company.
    with company_context(company):
        documents = list(
            KnowledgeDocument.objects.all().order_by("pk")
        )

    # Generate all embeddings before deleting existing vectors.
    # This protects the old index if embedding generation fails.
    points = []

    for document in documents:
        vector = generate_embedding(
            document.content,
            task="search_document",
        )

        points.append(
            models.PointStruct(
                id=document.pk,
                vector=vector,
                payload={
                    "company_id": company.pk,
                    "document_id": document.pk,
                    "title": document.title,
                    "content": document.content,
                    "source": document.source,
                },
            )
        )

    # Delete only this company's existing vectors.
    client.delete(
        collection_name=COLLECTION_NAME,
        points_selector=models.FilterSelector(
            filter=models.Filter(
                must=[
                    models.FieldCondition(
                        key="company_id",
                        match=models.MatchValue(value=company.pk),
                    )
                ]
            )
        ),
        wait=True,
    )

    # Insert the freshly generated vectors.
    if points:
        client.upsert(
            collection_name=COLLECTION_NAME,
            points=points,
            wait=True,
        )

    return len(points)
