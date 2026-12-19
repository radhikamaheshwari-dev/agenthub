
import pytest

from django.db import connection, models
from django.core.exceptions import ValidationError

from base.models import CompanyBaseModel
from base.context import company_context
from company.models import Company


class TestCompanyRecord(CompanyBaseModel):
    __test__ = False
    name = models.CharField(max_length=100)


    class Meta:
        app_label = "base"
        db_table = "test_company_record"


@pytest.fixture
def test_model_table(transactional_db):
    with connection.schema_editor() as schema_editor:
        schema_editor.create_model(TestCompanyRecord)

    yield

    # Commit pending database operations before dropping the table.
    with connection.cursor() as cursor:
        cursor.execute("SET CONSTRAINTS ALL IMMEDIATE")

    with connection.schema_editor() as schema_editor:
        schema_editor.delete_model(TestCompanyRecord)


@pytest.fixture
def companies(db):
    company_a = Company.objects.create(
        name="Company A",
        slug="company-a",
    )

    company_b = Company.objects.create(
        name="Company B",
        slug="company-b",
    )

    return company_a, company_b


@pytest.mark.django_db
def test_soft_delete(test_model_table, companies):
    company_a, _ = companies

    with company_context(company_a):
        record = TestCompanyRecord.objects.create(
            name="Test Record"
        )

        record_id = record.pk

        record.delete()

        # Record is hidden from the active manager.
        assert TestCompanyRecord.objects.count() == 0

        # Record still exists in the database.
        assert TestCompanyRecord.all_objects.count() == 1

        deleted_record = TestCompanyRecord.all_objects.get(
            pk=record_id
        )

        assert deleted_record.is_active is False


@pytest.mark.django_db
def test_company_is_assigned_automatically(
    test_model_table,
    companies,
):
    company_a, _ = companies

    with company_context(company_a):
        record = TestCompanyRecord.objects.create(
            name="Company A Record"
        )

        assert record.company_id == company_a.pk


@pytest.mark.django_db
def test_company_manager_filters_records(
    test_model_table,
    companies,
):
    company_a, company_b = companies

    with company_context(company_a):
        TestCompanyRecord.objects.create(
            name="Company A Record"
        )

    with company_context(company_b):
        TestCompanyRecord.objects.create(
            name="Company B Record"
        )

    with company_context(company_a):
        assert TestCompanyRecord.objects.count() == 1

        assert TestCompanyRecord.objects.filter(
            name="Company B Record"
        ).count() == 0

        assert TestCompanyRecord.all_objects.count() == 2


@pytest.mark.django_db
def test_no_company_context(
    test_model_table,
    companies,
):
    company_a, _ = companies

    # No company context: objects returns nothing.
    assert TestCompanyRecord.objects.count() == 0

    # Saving without a company must raise ValidationError.
    with pytest.raises(ValidationError):
        TestCompanyRecord.objects.create(
            name="Record Without Company"
        )

    # Explicit company context allows saving.
    with company_context(company_a):
        record = TestCompanyRecord.objects.create(
            name="Valid Record"
        )

        assert record.company_id == company_a.pk

