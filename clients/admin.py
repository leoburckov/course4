from django.contrib import admin
from .models import Client

@admin.register(Client)
class ClientAdmin(admin.ModelAdmin):
    list_display = ('email', 'full_name', 'owner', 'created_at')
    list_filter = ('created_at', 'owner')
    search_fields = ('email', 'full_name')
    readonly_fields = ('created_at', 'updated_at')