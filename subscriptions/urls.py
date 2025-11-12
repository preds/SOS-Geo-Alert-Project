from django.urls import path
from . import views

app_name = 'subscriptions'

urlpatterns = [
    path('', views.subscription_list, name='subscription_list'),
    path('create/', views.subscription_create, name='subscription_create'),
    path('<int:pk>/', views.subscription_detail, name='subscription_detail'),
    path('<int:pk>/edit/', views.subscription_edit, name='subscription_edit'),
    path('<int:pk>/activate/', views.subscription_activate, name='subscription_activate'),
    path('<int:pk>/suspend/', views.subscription_suspend, name='subscription_suspend'),
    path('<int:pk>/cancel/', views.subscription_cancel, name='subscription_cancel'),
    path('check-status/', views.check_subscriptions_status, name='check_subscriptions_status'),
]