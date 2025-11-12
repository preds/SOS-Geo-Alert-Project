# monitoring/urls.py
from django.urls import path
from . import views

app_name = 'monitoring'

urlpatterns = [
    path('map/', views.map_view, name='map'),  # Utilisez map au lieu de live-tracking
    path('health-monitoring/', views.health_monitoring_view, name='health_monitoring'),
]