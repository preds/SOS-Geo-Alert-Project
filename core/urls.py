# core/urls.py
from django.urls import path
from . import views

app_name = 'core'

urlpatterns = [
   
    path('', views.dashboard, name='dashboard'),
     path('dashboard/', views.dashboard, name='dashboard'), 
    #path('profile/', views.profile, name='profile'),
    path('settings/', views.app_settings, name='app_settings'),
    
   
    
    path('operators/', views.operators, name='operators'),
    path('audit-log/', views.audit_log, name='audit_log'),
   
    path('export/<str:model_type>/<str:format_type>/', views.export_data, name='export_data'),
   

]