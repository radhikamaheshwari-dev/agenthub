
import pytest

from io import StringIO
from django.core.management import call_command, CommandError
from django.contrib.auth import get_user_model

from company.models import Company


User = get_user_model()


@pytest.mark.django_db
def test_create_company_first_run():
    out = StringIO()

    call_command(
        "create_company",
        "Acme",
        admin_email="a@acme.com",
        stdout=out,
    )

    assert "Created" in out.getvalue()

    company = Company.all_objects.get(slug="acme")

    assert company.name == "Acme"
    assert company.users.filter(email="a@acme.com").count() == 1


@pytest.mark.django_db
def test_create_company_second_run():
    out = StringIO()

    call_command(
        "create_company",
        "Acme",
        admin_email="a@acme.com",
        stdout=out,
    )

    call_command(
        "create_company",
        "Acme",
        admin_email="a@acme.com",
        stdout=out,
    )

    assert "Created" in out.getvalue()
    assert "Already existed" in out.getvalue()

    company = Company.all_objects.get(slug="acme")

    assert Company.all_objects.filter(slug="acme").count() == 1
    assert company.users.filter(email="a@acme.com").count() == 1


@pytest.mark.django_db
def test_create_company_missing_admin_email():
    out = StringIO()

    with pytest.raises(CommandError):
        call_command(
            "create_company",
            "Acme",
            stdout=out,
        )
