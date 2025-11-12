from django.urls import path
from . import views

app_name = 'alerts'

urlpatterns = [
    path('', views.alerts_view, name='alerts'),
    path('history/', views.alert_history_view, name='alert_history'),
    path('<int:alert_id>/', views.alert_detail, name='alert_detail'),
    # path('<int:alert_id>/response/', views.create_alert_response, name='create_response'),
    # path('api/mobile/create/', views.mobile_create_alert, name='mobile_create_alert'),
    # path('<int:alert_id>/response/', views.create_response, name='create_response'),
    path('alert/<int:alert_id>/map/', views.alert_map_detail, name='alert_map_detail'),
    # Nouvelle route pour la carte de toutes les alertes
    path('map/all/', views.all_alerts_map, name='all_alerts_map'),
]