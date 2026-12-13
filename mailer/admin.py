from django.contrib import admin

from mailer.models import Recipient, Message, Broadcast, Attempt


@admin.register(Recipient)
class RecipientAdmin(admin.ModelAdmin):
    list_display = ('email', 'full_name', 'owner')
    search_fields = ('email', 'full_name')
    list_filter = ('owner',)

@admin.register(Message)
class MessageAdmin(admin.ModelAdmin):
    list_display = ('subject', 'owner')
    search_fields = ('subject', 'body')
    list_filter = ('owner',)


@admin.register(Broadcast)
class BroadcastAdmin(admin.ModelAdmin):
    list_display = ('id', 'status', 'start_time', 'end_time', 'message', 'owner')
    list_filter = ('status', 'owner')
    filter_horizontal = ('recipients',)
    readonly_fields = ('status',)


@admin.register(Attempt)
class AttemptAdmin(admin.ModelAdmin):
    list_display = ('id', 'broadcast', 'status', 'attempt_time')
    list_filter = ('status',)
    readonly_fields = ('attempt_time',)
