import pytest

from django.contrib.auth import get_user_model
from rest_framework.test import APIRequestFactory, force_authenticate
from rest_framework.views import APIView
from rest_framework.response import Response

from company.models import Company
from base.context import get_current_company
from base.permissions import HasCompanyAccess
from base.middleware import CompanyContextMiddleware

from types import SimpleNamespace


class CompanyContextTestView(APIView):
    permission_classes = [HasCompanyAccess]

    def get(self, request):
        company = get_current_company()

        return Response({
            "company_id": company.id if company else None
        })

class CompanyContextExceptionView(APIView):
    permission_classes = [HasCompanyAccess]

    def get(self, request):
        raise RuntimeError("Test exception")


@pytest.mark.django_db
def test_company_context_is_reset_after_request():
    User = get_user_model()

    company = Company.objects.create(
        name="Test Company",
        slug="test-company",
    )

    user = User.objects.create_user(
        email="test@example.com",
        password="testpassword123",
    )

    user.companies.add(company)
    user.current_company = company
    user.save(update_fields=["current_company"])

    factory = APIRequestFactory()
    request = factory.get("/test-company-context/")

    force_authenticate(request, user=user)

    request.user = user

    view = CompanyContextTestView.as_view()
    middleware = CompanyContextMiddleware(view)

    response = middleware(request)

    assert response.status_code == 200
    assert response.data["company_id"] == company.id

    assert get_current_company() is None

@pytest.mark.django_db
def test_company_context_is_reset_after_exception():
    User = get_user_model()

    company = Company.objects.create(
        name="Exception Test Company",
        slug="exception-test-company",
    )

    user = User.objects.create_user(
        email="exception@example.com",
        password="testpassword123",
    )

    user.companies.add(company)
    user.current_company = company
    user.save(update_fields=["current_company"])

    factory = APIRequestFactory()
    request = factory.get("/test-company-exception/")
    request.user = user
    force_authenticate(request, user=user)

    view = CompanyContextExceptionView.as_view()
    middleware = CompanyContextMiddleware(view)

    with pytest.raises(RuntimeError, match="Test exception"):
        middleware(request)

    assert get_current_company() is None


@pytest.mark.django_db
def test_active_company_grants_access():
    User = get_user_model()

    company = Company.objects.create(
        name="Active Test Company",
        slug="active-test-company",
    )

    user = User.objects.create_user(
        email="active@example.com",
        password="testpassword123",
    )

    user.companies.add(company)
    user.current_company = company
    user.save(update_fields=["current_company"])

    request = SimpleNamespace(
        user=user,
        _request=SimpleNamespace(),
    )

    permission = HasCompanyAccess()

    assert permission.has_permission(request, None) is True
    assert get_current_company() == company

    # Clean up the ContextVar after this direct permission test.
    from base.context import reset_current_company

    reset_current_company(request._request._company_context_token)


@pytest.mark.django_db
def test_inactive_company_denies_access():
    User = get_user_model()

    company = Company.objects.create(
        name="Inactive Test Company",
        slug="inactive-test-company",
    )

    user = User.objects.create_user(
        email="inactive@example.com",
        password="testpassword123",
    )

    user.companies.add(company)

    company.is_active = False
    company.save(update_fields=["is_active"])

    user.current_company = company
    user.save(update_fields=["current_company"])

    request = SimpleNamespace(
        user=user,
        _request=SimpleNamespace(),
    )

    permission = HasCompanyAccess()

    result = permission.has_permission(request, None)

    assert result is False
    assert permission.message == "Your selected company is inactive."
    assert get_current_company() is None
