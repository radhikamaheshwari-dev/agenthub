
from django.core.management.base import BaseCommand, CommandError

from scrapper.services.qdrant import (
    create_knowledge_collection,
    COLLECTION_NAME,
)


class Command(BaseCommand):
    help = "Set up the AgentHub Qdrant knowledge collection"

    def handle(self, *args, **options):
        try:
            client, collection_created, indexes_created = (
                create_knowledge_collection()
            )

            collection = client.get_collection(COLLECTION_NAME)

        except Exception as error:
            raise CommandError(
                f"Qdrant setup failed: {error}"
            ) from error

        if not collection_created and not indexes_created:
            self.stdout.write(
                self.style.SUCCESS(
                    "Everything already exists."
                )
            )
        else:
            self.stdout.write(
                self.style.SUCCESS(
                    "Qdrant collection and payload indexes are ready."
                )
            )

        self.stdout.write(
            f"Vector size: {collection.config.params.vectors.size}"
        )

        self.stdout.write(
            f"Payload indexes: {', '.join(collection.payload_schema.keys())}"
        )
