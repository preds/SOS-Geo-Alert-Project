from django.contrib import admin
from .models import SubscriptionPlan, ClientSubscription

@admin.register(SubscriptionPlan)
class SubscriptionPlanAdmin(admin.ModelAdmin):
    list_display = ['name', 'plan_type', 'price', 'duration_days', 'is_active']
    list_filter = ['plan_type', 'is_active']
    list_editable = ['price', 'is_active']

@admin.register(ClientSubscription)
class ClientSubscriptionAdmin(admin.ModelAdmin):
    list_display = ['client', 'plan', 'start_date', 'end_date', 'status', 'payment_status']
    list_filter = ['status', 'payment_status', 'plan__plan_type']
    search_fields = ['client__firstname', 'client__lastname']
    date_hierarchy = 'start_date'