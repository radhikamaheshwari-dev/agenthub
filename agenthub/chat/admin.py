from django.contrib import admin

# Register your models here.

from django.contrib import admin

from base.admin import CompanyScopedAdmin
from chat.models import Session, Conversation


class ConversationInline(admin.TabularInline):
    model = Conversation

    extra = 0
    can_delete = False

    fields = (
        "role",
        "content",
        "created_at",
    )

    readonly_fields = (
        "role",
        "content",
        "created_at",
    )

    ordering = ("created_at", "id")

    def has_add_permission(self, request, obj=None):
        return False


@admin.register(Session)
class SessionAdmin(CompanyScopedAdmin):
    list_display = (
        "id",
        "title",
        "user",
        "company",
        "created_at",
    )
    list_display_links = ("title",)
    search_fields = (
        "title",
        "user__email",
    )

    list_filter = (
        "company",
        "created_at",
    )

    inlines = [
        ConversationInline,
    ]
