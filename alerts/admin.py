from django.contrib import admin
from .models import Alert, AlertResponse, CommunicationLog

@admin.register(Alert)
class AlertAdmin(admin.ModelAdmin):
    list_display = ['id', 'client', 'alert_type', 'status', 'created_at', 'operator']
    list_filter = ['alert_type', 'status', 'created_at']
    search_fields = ['client__firstname', 'client__lastname', 'description']
    readonly_fields = ['created_at']
    date_hierarchy = 'created_at'

@admin.register(AlertResponse)
class AlertResponseAdmin(admin.ModelAdmin):
    list_display = ['id', 'alert', 'response_type', 'service_type', 'is_completed', 'created_at']
    list_filter = ['response_type', 'service_type', 'is_completed']
    search_fields = ['alert__client__firstname', 'message']

@admin.register(CommunicationLog)
class CommunicationLogAdmin(admin.ModelAdmin):
    list_display = ['id', 'alert', 'communication_type', 'is_outgoing', 'created_at']
    list_filter = ['communication_type', 'is_outgoing', 'created_at']
    search_fields = ['alert__client__firstname', 'message']