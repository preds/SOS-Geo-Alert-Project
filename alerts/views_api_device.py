#views_api.py

from rest_framework import status, permissions
from rest_framework.decorators import api_view, authentication_classes, permission_classes
from rest_framework.response import Response
from django.utils import timezone
from django.shortcuts import get_object_or_404
from django.contrib.auth.models import User
import json
import traceback  


from .models import Alert, AlertResponse, CommunicationLog
from .serializers import (
    ESP32AlertCreateSerializer, 
    ESP32AlertResponseSerializer,
    AlertSerializer,
    MobileAlertCreateSerializer,
    AlertResponseSerializer,
    CommunicationLogSerializer
)
from devices.models import Device
from clients.models import Client

  
# GESTION POUR LES DEVICES PHYSIQUE ESP32
@api_view(['POST'])
@authentication_classes([])
@permission_classes([])
def esp32_create_alert(request):
    """
    Endpoint pour recevoir les alertes de l'ESP32
    Exemple de données attendues:
    {
        "device_id": "ESP32_001",
        "client_id": 1,
        "alert_type": "medical",
        "description": "Chute détectée",
        "latitude": 48.8566,
        "longitude": 2.3522,
        "location_address": "Paris, France"
    }
    """
    try:
        # Log de la requête pour debug
        print(f"Requête reçue de l'ESP32: {request.data}")
        
        serializer = ESP32AlertCreateSerializer(data=request.data)
        
        if serializer.is_valid():
            alert = serializer.save()
            
            # Mettre à jour le statut du device
            device = alert.device
            device.last_activity = timezone.now()
            device.save()
            
            # Préparer la réponse pour l'ESP32
            response_data = {
                'alert_id': alert.id,
                'status': 'received',
                'message': 'Alerte créée avec succès',
                'needs_action': False,
                'timestamp': timezone.now().isoformat()
            }
            
            # Log de la communication
            CommunicationLog.objects.create(
                alert=alert,
                communication_type='app_message',
                message=f'Alerte créée via ESP32 - Device: {device.device_id}',
                is_outgoing=False
            )
            
            return Response(response_data, status=status.HTTP_201_CREATED)
        else:
            # En cas d'erreur, renvoyer une réponse adaptée pour l'ESP32
            error_response = {
                'status': 'error',
                'message': 'Données invalides',
                'errors': serializer.errors,
                'timestamp': timezone.now().isoformat()
            }
            return Response(error_response, status=status.HTTP_400_BAD_REQUEST)
            
    except Exception as e:
        # Gestion d'erreur générique
        error_response = {
            'status': 'error',
            'message': f'Erreur serveur: {str(e)}',
            'timestamp': timezone.now().isoformat()
        }
        return Response(error_response, status=status.HTTP_500_INTERNAL_SERVER_ERROR)

@api_view(['GET'])
@authentication_classes([])
@permission_classes([])
def esp32_alert_status(request, alert_id):
    """
    Endpoint pour que l'ESP32 vérifie le statut d'une alerte
    """
    try:
        alert = get_object_or_404(Alert, id=alert_id)
        
        response_data = {
            'alert_id': alert.id,
            'status': alert.status,
            'alert_type': alert.alert_type,
            'operator_assigned': alert.operator.get_full_name() if alert.operator else None,
            'needs_action': alert.status == 'pending',  # L'ESP32 peut avoir besoin d'action si l'alerte est en attente
            'last_update': alert.created_at.isoformat(),
            'timestamp': timezone.now().isoformat()
        }
        
        return Response(response_data, status=status.HTTP_200_OK)
        
    except Exception as e:
        error_response = {
            'status': 'error',
            'message': f'Erreur: {str(e)}',
            'timestamp': timezone.now().isoformat()
        }
        return Response(error_response, status=status.HTTP_500_INTERNAL_SERVER_ERROR)


@api_view(['POST'])
@authentication_classes([])
@permission_classes([])
def esp32_device_heartbeat(request):
    """
    Endpoint pour les pulsations (heartbeat) de l'ESP32
    Permet de vérifier que le device est en ligne
    """
    try:
        device_id = request.data.get('device_id')
        client_id = request.data.get('client_id')
        
        if not device_id or not client_id:
            return Response({
                'status': 'error',
                'message': 'device_id et client_id requis'
            }, status=status.HTTP_400_BAD_REQUEST)
        
        # Vérifier et mettre à jour le device - CORRECTION ICI
        device = get_object_or_404(Device, device_id=device_id, assigned_to_id=client_id)
        device.last_connection = timezone.now()
        device.connection_status = 'online'
        
        # Mettre à jour la batterie si fournie
        battery_level = request.data.get('battery_level')
        if battery_level is not None:
            device.battery_level = battery_level
            
        # Mettre à jour la localisation si fournie
        location = request.data.get('location')
        if location:
            device.last_known_location = location
            
        device.save()
        
        return Response({
            'status': 'success',
            'message': 'Heartbeat reçu',
            'device_status': 'online',
            'timestamp': timezone.now().isoformat()
        }, status=status.HTTP_200_OK)
        
    except Exception as e:
        return Response({
            'status': 'error',
            'message': f'Erreur: {str(e)}'
        }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)
        
        
@api_view(['GET'])
def pending_alerts_count(request):
    """API pour récupérer le nombre d'alertes en attente"""
    try:
        pending_count = Alert.objects.filter(status='pending').count()
        
        return Response({
            'success': True,
            'count': pending_count,
            'message': f'{pending_count} alerte(s) en attente'
        })
        
    except Exception as e:
        return Response({
            'success': False,
            'error': str(e)
        }, status=500)