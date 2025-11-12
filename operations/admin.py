from django.contrib import admin
from .models import OperatorShift, Intervention

@admin.register(OperatorShift)
class OperatorShiftAdmin(admin.ModelAdmin):
    list_display = ['operator', 'start_time', 'end_time', 'is_active']
    list_filter = ['is_active', 'start_time']
    search_fields = ['operator__username', 'operator__first_name']

@admin.register(Intervention)
class InterventionAdmin(admin.ModelAdmin):
    list_display = ['alert', 'service_type', 'status', 'estimated_arrival', 'created_at']
    list_filter = ['service_type', 'status', 'created_at']
    search_fields = ['alert__client__firstname', 'service_details']