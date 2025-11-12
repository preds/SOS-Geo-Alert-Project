from django.urls import path
from . import views

app_name = 'operations'

urlpatterns = [
    path('', views.operations_dashboard, name='dashboard'),
    path('interventions/', views.interventions_list, name='interventions'),
    path('shift/start/', views.start_shift, name='start_shift'),
]