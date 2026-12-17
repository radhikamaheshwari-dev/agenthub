import pytest

from django.contrib.auth import get_user_model
from rest_framework.test import APIClient

from company.models import Company


@pytest.mark.django_db
def test_switch_company_success():
    User = get_user_model()

    company = Company.objects.create(
        name="Company A",
        slug="company-a",
    )

    user = User.objects.create_user(
        email="switch@example.com",
        password="testpassword123",
    )

    user.companies.add(company)

    client = APIClient()
    client.force_authenticate(user=user)

    response = client.post(
        "/api/v1/auth/user/switch-company/",
        {"company_id": company.id},
        format="json",
    )

    assert response.status_code == 200

    user.refresh_from_db()
    assert user.current_company_id == company.id


@pytest.mark.django_db
def test_switch_company_without_token_returns_401():
    client = APIClient()

    response = client.post(
        "/api/v1/auth/user/switch-company/",
        {"company_id": 1},
        format="json",
    )

    assert response.status_code == 401


@pytest.mark.django_db
def test_switch_company_outside_membership_returns_403():
    User = get_user_model()

    company = Company.objects.create(
        name="Company B",
        slug="company-b",
    )

    user = User.objects.create_user(
        email="outsider@example.com",
        password="testpassword123",
    )

    client = APIClient()
    client.force_authenticate(user=user)

    response = client.post(
        "/api/v1/auth/user/switch-company/",
        {"company_id": company.id},
        format="json",
    )

    assert response.status_code == 403

    user.refresh_from_db()
    assert user.current_company_id is None