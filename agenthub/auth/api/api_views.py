from rest_framework import status
from rest_framework.permissions import AllowAny, IsAuthenticated
from rest_framework.response import Response
from rest_framework.views import APIView
from rest_framework.exceptions import ValidationError, PermissionDenied
from rest_framework_simplejwt.views import (
    TokenObtainPairView,
    TokenRefreshView,
    TokenBlacklistView,
)

from company.models import Company


class LoginView(TokenObtainPairView):
    permission_classes = [AllowAny]


class RefreshView(TokenRefreshView):
    permission_classes = [AllowAny]


class LogoutView(TokenBlacklistView):
    permission_classes = [IsAuthenticated]


class MeView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request):
        user = request.user

        companies = user.companies.all()

        return Response({
            "id": user.id,
            "email": user.email,
            "first_name": user.first_name,
            "last_name": user.last_name,
            "current_company": (
                {
                    "id": user.current_company.id,
                    "name": user.current_company.name,
                    "slug": user.current_company.slug,
                }
                if user.current_company else None
            ),
            "companies": [
                {
                    "id": company.id,
                    "name": company.name,
                    "slug": company.slug,
                }
                for company in companies
            ],
        })


class SwitchCompanyView(APIView):
    permission_classes = [IsAuthenticated]

    def post(self, request):
        company_id = request.data.get("company_id")

        if not company_id:
            raise ValidationError({
            "company_id": "This field is required."
            })

        company = request.user.companies.filter(
            pk=company_id
        ).first()

        if company is None:
            raise PermissionDenied(
            "You do not have access to this company."
        )

        request.user.current_company = company
        request.user.save(update_fields=["current_company"])

        return Response({
            "message": "Company switched successfully.",
            "current_company": {
                "id": company.id,
                "name": company.name,
                "slug": company.slug,
            },
        })