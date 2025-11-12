# clients/urls_api.py
from django.urls import path
from .api_views import *

app_name = 'clients_api'

urlpatterns = [
    # NOUVELLE ROUTE - Ajoutez cette ligne
    path('check-first-login/', check_first_login, name='check_first_login'),
    
    path('login/', client_login, name='client_login'),
    path('first-login/', first_login_set_password, name='first_login_set_password'),
    path('change-password/', change_password, name='change_password'),
    path('reset-password/', reset_password_request, name='reset_password_request'),
    path('admin/reset-password/<int:client_id>/', admin_reset_password, name='admin_reset_password'),
    
    # Routes profil (si vous les voulez)
    path('profile/', get_profile, name='get_profile'),
    path('profile/update/', update_profile, name='update_profile'),
]