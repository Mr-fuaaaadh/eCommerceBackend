from django.contrib import admin
from django.utils.html import format_html
from django.contrib.auth.admin import UserAdmin
from django.utils.translation import gettext_lazy as _
from .models import User


@admin.register(User)
class AdvancedUserAdmin(UserAdmin):
    """Advanced admin interface for custom User model."""

    # -------------------------
    # DISPLAY CONFIGURATION
    # -------------------------
    list_display = (
        "id",
        "avatar_preview",
        "username",
        "email",
        "colored_role",
        "phone",
        "email_verified",
        "is_active",
        "is_staff",
        "created_at",
    )
    list_display_links = ("id", "username", "email")
    list_editable = ("is_active",)              # Inline toggle
    list_filter = (
        "role",
        "email_verified",
        "is_active",
        "is_staff",
        ("created_at", admin.DateFieldListFilter),
    )
    search_fields = ("username", "email", "phone")
    ordering = ("-created_at",)
    date_hierarchy = "created_at"               # Top-level date drill-down
    list_per_page = 25
    list_max_show_all = 100

    # -------------------------
    # FIELDSETS & FORMS
    # -------------------------
    fieldsets = (
        (_("Account Info"), {
            "fields": (
                "username",
                "email",
                "password",
                "role",
                "phone",
                "avatar",
                "email_verified",
            )
        }),
        (_("Permissions"), {
            "fields": (
                "is_active",
                "is_staff",
                "is_superuser",
                "groups",
                "user_permissions",
            ),
            "classes": ("collapse",),  # Collapsible section
        }),
        (_("Important Dates"), {
            "fields": ("last_login", "date_joined", "created_at", "updated_at"),
        }),
    )

    add_fieldsets = (
        (None, {
            "classes": ("wide",),
            "fields": (
                "username",
                "email",
                "password1",
                "password2",
                "role",
                "phone",
                "avatar",
                "email_verified",
                "is_active",
                "is_staff",
            ),
        }),
    )

    readonly_fields = ("created_at", "updated_at", "last_login", "date_joined")

    # -------------------------
    # CUSTOM ACTIONS
    # -------------------------
    actions = ["activate_users", "deactivate_users", "mark_email_verified"]

    @admin.action(description="✅ Activate selected users")
    def activate_users(self, request, queryset):
        updated = queryset.update(is_active=True)
        self.message_user(request, f"{updated} users have been activated.")

    @admin.action(description="🚫 Deactivate selected users")
    def deactivate_users(self, request, queryset):
        updated = queryset.update(is_active=False)
        self.message_user(request, f"{updated} users have been deactivated.")

    @admin.action(description="📧 Mark email as verified")
    def mark_email_verified(self, request, queryset):
        updated = queryset.update(email_verified=True)
        self.message_user(request, f"{updated} users marked as email verified.")

    # -------------------------
    # CUSTOM COLUMN RENDERING
    # -------------------------
    def colored_role(self, obj):
        colors = {
            "admin": "red",
            "vendor": "green",
            "customer": "blue",
        }
        color = colors.get(obj.role, "gray")
        return format_html(
            '<span style="color:white; background:{}; padding:2px 8px; border-radius:6px;">{}</span>',
            color,
            obj.get_role_display()
        )
    colored_role.short_description = "Role"

    def avatar_preview(self, obj):
        if obj.avatar:
            return format_html('<img src="{}" width="40" height="40" style="border-radius:50%;" />', obj.avatar.url)
        return "—"
    avatar_preview.short_description = "Avatar"

    # -------------------------
    # PERFORMANCE
    # -------------------------
    # Avoid N+1 queries for related objects
    def get_queryset(self, request):
        qs = super().get_queryset(request)
        return qs.select_related()
