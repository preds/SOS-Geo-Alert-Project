from django.urls import path
from . import views

app_name = 'analytics'

urlpatterns = [
    path('analytics/', views.analytics_view, name='analytics'),
    path('reports/', views.reports_view, name='reports'),
    path('health-trends/', views.health_trends_view, name='health-trends'),
]