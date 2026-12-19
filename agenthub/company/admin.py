
from django.contrib import admin
from unfold.admin import ModelAdmin
from django.urls import path
from django.template.response import TemplateResponse

from .models import Company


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

    actions = ["activate_companies", "deactivate_companies"]

    
    def get_queryset(self, request):
        if request.user.is_superuser:
            return Company.all_objects.all()

        return Company.objects.filter(
            pk__in=request.user.companies.values("pk")
        )
        

    @admin.action(description="Activate selected companies")
    def activate_companies(self, request, queryset):
        updated = queryset.update(is_active=True)
        self.message_user(
            request,
            f"{updated} company/companies activated."
        )

    @admin.action(description="Deactivate selected companies")
    def deactivate_companies(self, request, queryset):
        updated = queryset.update(is_active=False)
        self.message_user(
            request,
            f"{updated} company/companies deactivated."

        )

    def get_urls(self):
        urls = super().get_urls()

        custom_urls = [
            path(
                "custom-dashboard/",
                self.admin_site.admin_view(self.custom_dashboard_view),
                name="company_company_custom_dashboard",
            ),
        ]

        return custom_urls + urls


    def custom_dashboard_view(self, request):
        context = {
            **self.admin_site.each_context(request),
            "title": "AgentHub Workspace",
            "opts": self.model._meta,
        }

        return TemplateResponse(
            request,
            "admin/custom_dashboard.html",
            context,
        )
