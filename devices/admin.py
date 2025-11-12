from django.contrib import admin
from .models import Device

@admin.register(Device)
class DeviceAdmin(admin.ModelAdmin):
    list_display = [
        'name', 
        'device_id', 
        'device_type', 
        'status', 
        'connection_status',
        'battery_level',
        'assigned_to',
        'last_connection'
    ]
    
    list_filter = [
        'device_type', 
        'status', 
        'connection_status',
        'gps_enabled',
        'sos_button_enabled',
        'created_at'
    ]
    
    search_fields = [
        'name', 
        'device_id', 
        'model', 
        'serial_number',
        'assigned_to__firstname',
        'assigned_to__lastname'
    ]
    
    readonly_fields = ['created_at', 'updated_at', 'last_connection']
    
    fieldsets = (
        ('Informations de base', {
            'fields': (
                'name', 'device_id', 'device_type', 'model', 'serial_number'
            )
        }),
        ('Statut et connexion', {
            'fields': (
                'status', 'connection_status', 'battery_level',
                'gps_enabled', 'sos_button_enabled', 'last_connection'
            )
        }),
        ('Assignation', {
            'fields': ('assigned_to',)
        }),
        ('Technique', {
            'fields': (
                'firmware_version', 'signal_strength',
                'last_known_location', 'ip_address'
            ),
            'classes': ('collapse',)
        }),
        ('Maintenance', {
            'fields': (
                'purchase_date', 'warranty_until',
                'last_maintenance', 'next_maintenance'
            ),
            'classes': ('collapse',)
        }),
        ('Métadonnées', {
            'fields': ('notes', 'created_at', 'updated_at'),
            'classes': ('collapse',)
        }),
    )
    
    def get_queryset(self, request):
        return super().get_queryset(request).select_related('assigned_to')