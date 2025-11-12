#url_api
from django.urls import path, include
from . import views_api_device, views_api_mobile_app

app_name = 'alerts_api'

# URLs APPLICATION MOBILE
mobile_urls = [
    # Alertes
    path('alert/create/', views_api_mobile_app.mobile_create_alert, name='mobile_alert_create'),
    path('alert/history/', views_api_mobile_app.mobile_alert_history, name='mobile_alert_history'),
    path('alert/<int:alert_id>/', views_api_mobile_app.mobile_alert_detail, name='mobile_alert_detail'),
    path('alert/<int:alert_id>/cancel/', views_api_mobile_app.mobile_cancel_alert, name='mobile_alert_cancel'),
]

# URLs DEVICES ESP32  
device_urls = [
    # Alertes devices
    path('alert/create/', views_api_device.esp32_create_alert, name='device_alert_create'),
    path('alert/<int:alert_id>/status/', views_api_device.esp32_alert_status, name='device_alert_status'),
    
    # Santé device
    path('heartbeat/', views_api_device.esp32_device_heartbeat, name='device_heartbeat'),
  
     path('esp32/<int:alert_id>/status/', views_api_device.esp32_alert_status, name='esp32_alert_status'),
]

# URLs PARTAGÉES
shared_urls = [
    path('pending-count/', views_api_device.pending_alerts_count, name='alerts_pending_count'),
]

urlpatterns = [
    path('mobile/', include(mobile_urls)),
    path('device/', include(device_urls)), 
    path('', include(shared_urls)),
]