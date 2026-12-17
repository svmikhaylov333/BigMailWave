from django.contrib import admin

from mailer.models import Recipient, Message, Broadcast, Attempt

def is_manager(user):
    return user.is_superuser or user.groups.filter(name='manager').exists()


class OwnerOrManagerAdmin(admin.ModelAdmin):
    def get_queryset(self, request):
        qs = super().get_queryset(request)
        if is_manager(request.user):
            return qs
        return qs.filter(owner=request.user)

    def save_model(self, request, obj, form, change):
        if not change and hasattr(obj, 'owner') and not obj.owner_id:
            obj.owner = request.user
        super().save_model(request, obj, form, change)

    def has_change_permission(self, request, obj=None):
        if is_manager(request.user):
            return True
        if obj is not None:
            return obj.owner_id == request.user.id
        return super().has_change_permission(request, obj)

    def has_delete_permission(self, request, obj=None):
        if is_manager(request.user):
            return True
        if obj is not None:
            return obj.owner_id == request.user.id
        return super().has_delete_permission(request, obj)


@admin.register(Recipient)
class RecipientAdmin(OwnerOrManagerAdmin):
    list_display = ('email', 'full_name', 'owner')
    search_fields = ('email', 'full_name')
    list_filter = ('owner',)

@admin.register(Message)
class MessageAdmin(OwnerOrManagerAdmin):
    list_display = ('subject', 'owner')
    search_fields = ('subject', 'body')
    list_filter = ('owner',)


@admin.register(Broadcast)
class BroadcastAdmin(OwnerOrManagerAdmin):
    list_display = ('id', 'status', 'start_time', 'end_time', 'message', 'owner')
    list_filter = ('status', 'owner')
    filter_horizontal = ('recipients',)
    # readonly_fields = ('status',)

    def get_readonly_fields(self, request, obj=None):
        if not request.user.is_superuser and request.user.groups.filter(name='manager').exists():
            return [f.name for f in Broadcast._meta.fields if f.name not in ('status', 'id')]
        return super().get_readonly_fields(request, obj)


@admin.register(Attempt)
class AttemptAdmin(admin.ModelAdmin):
    list_display = ('id', 'broadcast', 'status', 'attempt_time')
    list_filter = ('status',)
    readonly_fields = ('attempt_time',)

    def get_queryset(self, request):
        qs = super().get_queryset(request)
        if is_manager(request.user):
            return qs
        return qs.filter(broadcast__owner=request.user)