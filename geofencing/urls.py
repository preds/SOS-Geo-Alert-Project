from django.urls import path
from . import views

app_name = 'geofencing'

urlpatterns = [
    path('safety-zones/', views.safety_zones_view, name='safety-zones'),
    path('geofencing/', views.geofencing_view, name='geofencing'),
    path('zone-violations/', views.zone_violations_view, name='zone-violations'),
]