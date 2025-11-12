#url_api
from django.urls import path
#from . import views_api
from . import views_api_device,views_api_mobile_app

app_name = 'alerts_api'

urlpatterns = [
    # Création d'alerte
    path('mobile/create/', views_api_mobile_app.mobile_create_alert, name='mobile_create_alert'),
    path('esp32/create/', views_api_device.esp32_create_alert, name='esp32_create_alert'),
    
    # Historique et détails
    path('mobile/history/', views_api_mobile_app.mobile_alert_history, name='mobile_alert_history'),
    path('mobile/<int:alert_id>/', views_api_mobile_app.mobile_alert_detail, name='mobile_alert_detail'),
    
    # Statut pour ESP32
    path('esp32/<int:alert_id>/status/', views_api_device.esp32_alert_status, name='esp32_alert_status'),
    path('esp32/heartbeat/', views_api_device.esp32_device_heartbeat, name='esp32_heartbeat'),
    
    # Actions
    path('mobile/<int:alert_id>/cancel/', views_api_mobile_app.mobile_cancel_alert, name='mobile_cancel_alert'),
    
    #notifs alertes
    path('alerts/pending-count/', views_api_device.pending_alerts_count, name='pending_alerts_count'),
    
    
]