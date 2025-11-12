# sos_geo_alert/urls.py
from django.contrib import admin
from django.urls import path, include
from django.conf import settings
from django.conf.urls.static import static
from django.contrib.auth import views as auth_views
from core.views import CustomLoginView, dashboard

urlpatterns = [
    path('admin/', admin.site.urls),
    
    # Authentification
    path('login/', CustomLoginView.as_view(), name='login'),
    path('accounts/login/', auth_views.LoginView.as_view(), name='login'),
    path('accounts/logout/', auth_views.LogoutView.as_view(), name='logout'),
    
    # Page d'accueil
    path('', dashboard, name='dashboard'),
    path('dashboard/', dashboard, name='dashboard'),
    
    # Applications
    path('core/', include('core.urls')),
    path('users/', include('users.urls')),
    path('clients/', include('clients.urls')),
    path('devices/', include('devices.urls')),
    path('operations/', include('operations.urls')),
    path('subscriptions/', include('subscriptions.urls')),
    path('carriers/', include('carriers.urls')),
    
    # Monitoring - IMPORTANT: pas de doublon pour map/
    path('monitoring/', include('monitoring.urls')),  # Cela inclut monitoring/map/
    
    path('alerts/', include('alerts.urls')),
    path('geofencing/', include('geofencing.urls')),
    path('analytics/', include('analytics.urls')),
    
    # APIs
    path('api/auth/', include('clients.urls_api')),
    path('api/alerts/', include('alerts.urls_api')),
    path('api/', include('alerts.urls_api')),
] + static(settings.STATIC_URL, document_root=settings.STATIC_ROOT)