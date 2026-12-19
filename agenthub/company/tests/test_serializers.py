
import pytest

from datetime import timedelta

from django.contrib.auth import get_user_model
from django.utils import timezone

from rest_framework.test import APIRequestFactory

from company.models import Company
from company.api.serializers import CompanySerializer


@pytest.mark.django_db
def test_create_sets_created_by_and_updated_by():
    User = get_user_model()
    user = User.objects.create_user(
        email="creator@example.com",
        password="testpassword123",
    )

    request = APIRequestFactory().post("/companies/")
    request.user = user

    serializer = CompanySerializer(
        data={
            "name": "Test Company",
            "slug": "test-company",
        },
        context={"request": request},
    )

    assert serializer.is_valid(), serializer.errors

    company = serializer.save()

    assert company.created_by == user
    assert company.updated_by == user


@pytest.mark.django_db
def test_update_changes_updated_by_but_preserves_created_by():
    User = get_user_model()

    creator = User.objects.create_user(
        email="creator@example.com",
        password="testpassword123",
    )

    updater = User.objects.create_user(
        email="updater@example.com",
        password="testpassword123",
    )

    company = Company.objects.create(
        name="Original Company",
        slug="original-company",
        created_by=creator,
        updated_by=creator,
    )

    old_created_by = company.created_by_id

    old_updated_at = timezone.now() - timedelta(days=1)
    Company.objects.filter(pk=company.pk).update(
        updated_at=old_updated_at
    )
    company.refresh_from_db()

    request = APIRequestFactory().patch("/companies/")
    request.user = updater

    serializer = CompanySerializer(
        company,
        data={"name": "Updated Company"},
        partial=True,
        context={"request": request},
    )

    assert serializer.is_valid(), serializer.errors

    updated_company = serializer.save()

    assert updated_company.created_by_id == old_created_by
    assert updated_company.updated_by == updater
    assert updated_company.updated_at > old_updated_at


@pytest.mark.django_db
def test_client_cannot_override_created_by():
    User = get_user_model()

    actual_user = User.objects.create_user(
        email="actual@example.com",
        password="testpassword123",
    )

    fake_user = User.objects.create_user(
        email="fake@example.com",
        password="testpassword123",
    )

    request = APIRequestFactory().post("/companies/")
    request.user = actual_user

    serializer = CompanySerializer(
        data={
            "name": "Secure Company",
            "slug": "secure-company",
            "created_by": fake_user.pk,
        },
        context={"request": request},
    )

    assert serializer.is_valid(), serializer.errors

    company = serializer.save()

    assert company.created_by == actual_user
    assert company.created_by != fake_user
