from company.models import Company
from base.serializers import BaseModelSerializer


class CompanySerializer(BaseModelSerializer):
    class Meta(BaseModelSerializer.Meta):
        model = Company
        fields = "__all__"