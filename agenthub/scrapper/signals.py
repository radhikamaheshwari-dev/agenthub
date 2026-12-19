from django.db.models.signals import post_delete
from django.dispatch import receiver
from qdrant_client import models

from scrapper.models import Chunk
from scrapper.services.qdrant import (
    COLLECTION_NAME,
    get_qdrant_client,
)


@receiver(post_delete, sender=Chunk)
def delete_chunk_from_qdrant(sender, instance, **kwargs):
    client = get_qdrant_client()

    client.delete(
        collection_name=COLLECTION_NAME,
        points_selector=models.PointIdsList(
            points=[str(instance.qdrant_point_id)]
        ),
        wait=True,
    )