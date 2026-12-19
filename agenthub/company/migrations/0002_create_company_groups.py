
from django.db import migrations


def create_groups_and_permissions(apps, schema_editor):
    Group = apps.get_model("auth", "Group")
    Permission = apps.get_model("auth", "Permission")
    ContentType = apps.get_model("contenttypes", "ContentType")

    # Create the two groups
    company_admin, _ = Group.objects.get_or_create(
        name="Company admin"
    )

    Group.objects.get_or_create(
        name="Member"
    )

    # Get the Company model's content type
    content_type, _ = ContentType.objects.get_or_create(
        app_label="company",
        model="company",
    )

    # Create the custom permission
    permission, _ = Permission.objects.get_or_create(
        codename="manage_company_users",
        content_type=content_type,
        defaults={
            "name": "Can manage company users"
        },
    )

    # Assign permission to Company admin
    company_admin.permissions.add(permission)


def reverse_groups_and_permissions(apps, schema_editor):
    Group = apps.get_model("auth", "Group")

    Group.objects.filter(
        name__in=["Company admin", "Member"]
    ).delete()


class Migration(migrations.Migration):

    dependencies = [
        ("company", "0001_initial"),
        ("accounts", "0002_initial"),
    ]

    operations = [
        migrations.RunPython(
            create_groups_and_permissions,
            reverse_groups_and_permissions,
        ),
    ]
