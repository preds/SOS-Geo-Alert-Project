# users/urls.py
from django.urls import path
from . import views

app_name = 'users'

urlpatterns = [
    path('', views.users, name='users'),  
    path('add/', views.add_user, name='add_user'),
    path('edit/<int:user_id>/', views.edit_user, name='edit_user'),
    path('toggle/<int:user_id>/', views.toggle_user, name='toggle_user'),
    path('delete/<int:user_id>/', views.delete_user, name='delete_user'),
]