
from django.core.management.base import BaseCommand, CommandError

from scrapper.services.qdrant import (
    create_knowledge_collection,
    COLLECTION_NAME,
)


class Command(BaseCommand):
    help = "Set up the AgentHub knowledge collection in Qdrant"

    def handle(self, *args, **options):
        try:
            client = create_knowledge_collection()
            collection = client.get_collection(COLLECTION_NAME)

        except Exception as error:
            raise CommandError(
                f"Qdrant setup failed: {error}"
            ) from error

        self.stdout.write(
            self.style.SUCCESS(
                f"Qdrant collection '{COLLECTION_NAME}' is ready."
            )
        )

        self.stdout.write(
            f"Vector size: {collection.config.params.vectors.size}"
        )
