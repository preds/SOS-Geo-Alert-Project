# devices/urls.py
from django.urls import path
from . import views

app_name = 'devices'

urlpatterns = [
    path('', views.devices_view, name='devices'),
    path('add/', views.add_device, name='add_device'),
    path('edit/<int:device_id>/', views.edit_device, name='edit_device'),
    path('delete/<int:device_id>/', views.delete_device, name='delete_device'),
    path('export/', views.export_devices, name='export_devices'),  # Nouvelle URL
    path('<int:device_id>/', views.device_detail, name='device_detail'), 
    
    
     # Heartbeats
    path('heartbeats/', views.device_heartbeats, name='device_heartbeats'),
    path('heartbeats/<int:device_id>/', views.device_heartbeats, name='device_heartbeat_detail'),
]