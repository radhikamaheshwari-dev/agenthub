
from rest_framework import serializers


class BaseModelSerializer(serializers.ModelSerializer):

    def create(self, validated_data):
        user = self.context["request"].user

        validated_data["created_by"] = user
        validated_data["updated_by"] = user

        return super().create(validated_data)

    def update(self, instance, validated_data):
        user = self.context["request"].user

        validated_data["updated_by"] = user

        return super().update(instance, validated_data)

    class Meta:
        read_only_fields = (
            "created_by",
            "updated_by",
            "created_at",
            "updated_at",
            "company",
        )
