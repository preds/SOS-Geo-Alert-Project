from django.urls import path,include
from . import views
from django.contrib.auth.views import LogoutView
from .views import CustomLoginView

urlpatterns = [
    # Use your CustomLoginView instead of the built-in LoginView
    path('login/', CustomLoginView.as_view(), name='login'),
    path('logout/', LogoutView.as_view(next_page='login'), name='logout'),
    path('', views.dashboard, name='dashboard'),
    path('dashboard/', views.dashboard, name='dashboard'),  # Add explicit dashboard URL
    path('map/', views.map_view, name='map'),
    path('incidents/', views.incidents, name='incidents'),
    path('devices/', include('devices.urls')),
    path('clients/', include('clients.urls')),
    path('operators/', views.operators, name='operators'),
    path('audit-log/', views.audit_log, name='audit_log'),
    path('settings/', views.settings, name='settings'),
    path('users/', views.users, name='users'),
   path('users/add/', views.add_new_user, name='add_new_user'),
]