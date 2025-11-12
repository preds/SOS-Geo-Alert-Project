from django.urls import path
from . import views

app_name = 'carriers'

urlpatterns = [
    path('we/', views.wearers_view, name='wearers'),
    path('emergency-contacts/', views.emergency_contacts_view, name='emergency-contacts'),
]