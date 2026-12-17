from django.contrib import admin
from .models import Company
from unfold.admin import ModelAdmin


@admin.register(Company)
class CompanyAdmin(ModelAdmin):
    list_display = (
        "name",
        "slug",
        "monthly_token_budget",
        "is_active",
        "created_at",
    )

    search_fields = ("name", "slug")
    list_filter = ("is_active",)
    prepopulated_fields = {"slug": ("name",)}
