# clients/urls.py
from django.urls import path, include
from . import views

app_name = 'clients'

urlpatterns = [
    path('', views.clients_view, name='clients'),
    path('add/', views.add_client, name='add_client'),
    path('edit/<int:client_id>/', views.edit_client, name='edit_client'),
    path('delete/<int:client_id>/', views.delete_client, name='delete_client'),
    path('api/devices/', views.get_available_devices, name='get_available_devices'),
    path('api/appareils-disponibles/', views.get_available_devices, name='get_available_devices'),
    path('<int:client_id>/', views.client_detail, name='client_detail'), 
    path('export/csv/', views.export_clients_csv, name='export_clients_csv'),
    
    # API URLs
    path('api/auth/', include('clients.urls_api')),
]