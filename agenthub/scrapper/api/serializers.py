from rest_framework import serializers
from scrapper.services.url_validator import validate_url

from scrapper.models import ScrapingRequest


class ScrapingRequestSerializer(serializers.ModelSerializer):
    """
    Serializer for displaying scraping request details.
    """

    class Meta:
        model = ScrapingRequest
        fields = [
            "id",
            "kind",
            "upload_mode",
            "title",
            "url",
            "file",
            "raw_text",
            "status",
            "error",
            "chunk_count",
            "last_ingested_at",
            "created_at",
        ]
        read_only_fields = fields


class ScrapingRequestCreateSerializer(serializers.ModelSerializer):
    """
    Serializer for creating a scraping request.
    """

    class Meta:
        model = ScrapingRequest
        fields = [
            "kind",
            "upload_mode",
            "title",
            "url",
            "file",
            "raw_text",
        ]

        extra_kwargs = {
            "title": {"required": False},
            "url": {"required": False, "allow_null": True, "allow_blank": True},
            "file": {"required": False, "allow_null": True},
            "raw_text": {"required": False, "allow_blank": True},
        }

    def validate(self, attrs):
        kind = attrs.get("kind")

        if kind == ScrapingRequest.Kind.SITE:
            raise serializers.ValidationError({
                "kind": "Website crawling is not supported yet."
            })

        if kind == ScrapingRequest.Kind.URL:
            if not attrs.get("url"):
                raise serializers.ValidationError({
                    "url": "URL is required for URL scraping."
                })

            try:
                validate_url(attrs["url"])
            except ValueError as error:
                raise serializers.ValidationError({
                    "url": str(error)
                })

        elif kind in [
            ScrapingRequest.Kind.PDF,
            ScrapingRequest.Kind.CSV,
        ]:
            if not attrs.get("file"):
                raise serializers.ValidationError({
                    "file": "A file is required for this scraping kind."
                })

        elif kind == ScrapingRequest.Kind.TEXT:
            if not attrs.get("raw_text", "").strip():
                raise serializers.ValidationError({
                    "raw_text": "Text cannot be empty."
                })

        return attrs