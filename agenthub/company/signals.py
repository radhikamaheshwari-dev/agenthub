
import uuid

from django.db.models.signals import pre_save, post_save
from django.dispatch import receiver
from qdrant_client import models

from company.models import Company
from scrapper.services.chunking import ChunkingService
from scrapper.services.embeddings import generate_embeddings
from scrapper.services.qdrant import COLLECTION_NAME, get_qdrant_client


PROFILE_NAMESPACE = uuid.UUID(
    "87654321-4321-8765-4321-876543218765"
)


@receiver(pre_save, sender=Company)
def remember_old_profile(sender, instance, **kwargs):
    """
    Remember the existing profile before saving.
    """

    if instance.pk:
        instance._old_profile = (
            Company.all_objects
            .filter(pk=instance.pk)
            .values_list("profile", flat=True)
            .first()
        )
    else:
        instance._old_profile = None


@receiver(post_save, sender=Company)
def embed_company_profile(sender, instance, created, **kwargs):
    """
    Re-embed the company profile whenever it changes.
    """

    old_profile = getattr(instance, "_old_profile", None)

    if not created and old_profile == instance.profile:
        return

    client = get_qdrant_client()

    # Delete only this company's existing profile points.
    client.delete(
        collection_name=COLLECTION_NAME,
        points_selector=models.FilterSelector(
            filter=models.Filter(
                must=[
                    models.FieldCondition(
                        key="company_id",
                        match=models.MatchValue(value=instance.pk),
                    ),
                    models.FieldCondition(
                        key="kind",
                        match=models.MatchValue(value="profile"),
                    ),
                ],
            ),
        ),
        wait=True,
    )

    # An empty profile has no chunks to embed.
    if not instance.profile or not instance.profile.strip():
        return

    chunker = ChunkingService(size=400, overlap=60)
    chunks = chunker.split(instance.profile)

    points = []

    # Generate embeddings in batches of 32.
    for start in range(0, len(chunks), 32):
        batch = chunks[start:start + 32]

        vectors = generate_embeddings(
            batch,
            task="search_document",
        )

        for offset, (chunk, vector) in enumerate(
            zip(batch, vectors)
        ):
            chunk_index = start + offset

            point_id = str(
                uuid.uuid5(
                    PROFILE_NAMESPACE,
                    f"{instance.pk}:{chunk_index}",
                )
            )

            points.append(
                models.PointStruct(
                    id=point_id,
                    vector=vector,
                    payload={
                        "company_id": instance.pk,
                        "kind": "profile",
                        "chunk_index": chunk_index,
                        "text": chunk,
                    },
                )
            )

    if points:
        client.upsert(
            collection_name=COLLECTION_NAME,
            points=points,
            wait=True,
        )
