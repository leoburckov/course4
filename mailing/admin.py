from django.contrib import admin
from .models import Message, Mailing, MailingAttempt


@admin.register(Message)
class MessageAdmin(admin.ModelAdmin):
    list_display = ('subject', 'owner', 'created_at')
    list_filter = ('created_at', 'owner')
    search_fields = ('subject', 'body')


@admin.register(Mailing)
class MailingAdmin(admin.ModelAdmin):
    list_display = ('id', 'message', 'status', 'start_time', 'end_time', 'owner')
    list_filter = ('status', 'start_time', 'owner')
    filter_horizontal = ('clients',)


@admin.register(MailingAttempt)
class MailingAttemptAdmin(admin.ModelAdmin):
    list_display = ('mailing', 'client', 'status', 'attempt_time')
    list_filter = ('status', 'attempt_time')
    readonly_fields = ('attempt_time',)
