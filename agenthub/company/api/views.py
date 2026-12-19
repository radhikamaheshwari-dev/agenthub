from rest_framework.generics import ListAPIView, RetrieveAPIView
from rest_framework.permissions import IsAuthenticated
from company.models import Company
from company.api.serializers import CompanySerializer


class CompanyListView(ListAPIView):
    serializer_class = CompanySerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        return self.request.user.companies.filter(is_active=True)


class CompanyDetailView(RetrieveAPIView):
    serializer_class = CompanySerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        return self.request.user.companies.filter(is_active=True)