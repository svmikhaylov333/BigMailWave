from django.contrib import admin
from users.models import User
from django.contrib.auth.admin import UserAdmin as BaseUserAdmin


def is_manager(user):
    return user.is_superuser or user.groups.filter(name='manager').exists()


@admin.register(User)
class UserAdmin(BaseUserAdmin):
    list_display = ("id", "email", "is_active", "is_staff", "is_superuser")
    list_filter = ("is_active", "is_staff", "is_superuser", "groups")
    search_fields = ("email",)
    ordering = ("id",)

    fieldsets = BaseUserAdmin.fieldsets + (
        ("Дополнительно", {"fields": ("phone", "country", "avatar", "token")}),
    )
    add_fieldsets = BaseUserAdmin.add_fieldsets + (
        ("Дополнительно", {"fields": ("email", "phone", "country")}),
    )

    filter_horizontal = ("groups", "user_permissions")

    def get_queryset(self, request):
        qs = super().get_queryset(request)
        if request.user.is_superuser or request.user.groups.filter(name='manager').exists():
            return qs
        return qs.none()

    def get_readonly_fields(self, request, obj=None):
        if not request.user.is_superuser and request.user.groups.filter(name='manager').exists():
            return [f.name for f in User._meta.fields if f.name not in ('is_active', 'id')]
        return super().get_readonly_fields(request, obj)

    def has_add_permission(self, request):
        if not request.user.is_superuser and request.user.groups.filter(name='manager').exists():
            return False
        return super().has_add_permission(request)

    def has_delete_permission(self, request, obj=None):
        if not request.user.is_superuser and request.user.groups.filter(name='manager').exists():
            return False
        return super().has_delete_permission(request, obj)