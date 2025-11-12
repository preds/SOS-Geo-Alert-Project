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

@api_view(['POST'])
@permission_classes([permissions.IsAuthenticated])
def mobile_create_alert(request):
    """
    Créer une alerte depuis l'application mobile
    """
    try:
        print(f"=== MOBILE CREATE ALERT ===")
        print(f"User: {request.user}")
        print(f"User ID: {request.user.id}")
        print(f"User type: {type(request.user)}")
        
        # CORRECTION: Chercher le Client correspondant à l'User
        from clients.models import Client
        try:
            # Si request.user est un User standard, chercher le Client par email
            if hasattr(request.user, 'email'):
                client = Client.objects.get(email=request.user.email)
                print(f"✅ Client trouvé par email: {client.firstname} {client.lastname}")
            else:
                # Sinon, essayer par ID
                client = Client.objects.get(id=request.user.id)
                print(f"✅ Client trouvé par ID: {client.firstname} {client.lastname}")
                
        except Client.DoesNotExist:
            print("❌ Aucun Client trouvé pour cet utilisateur")
            return Response({
                'success': False,
                'error': 'Aucun profil client associé à cet utilisateur'
            }, status=status.HTTP_400_BAD_REQUEST)
        
        serializer = MobileAlertCreateSerializer(
            data=request.data, 
            context={'request': request, 'client': client}
        )
        
        if serializer.is_valid():
            # Créer l'alerte avec le client
            alert = serializer.save()
            
            # Serializer pour la réponse
            response_serializer = AlertSerializer(alert)
            
            # Log de communication automatique
            CommunicationLog.objects.create(
                alert=alert,
                communication_type='app_message',
                message=f'Alerte {alert.get_alert_type_display()} créée depuis l\'application mobile',
                is_outgoing=False
            )
            
            return Response({
                'success': True,
                'message': 'Alerte créée avec succès',
                'data': response_serializer.data
            }, status=status.HTTP_201_CREATED)
        else:
            return Response({
                'success': False,
                'error': serializer.errors
            }, status=status.HTTP_400_BAD_REQUEST)
            
    except Exception as e:
        print(f"❌ Erreur création alerte: {str(e)}")
        import traceback
        print(f"Traceback: {traceback.format_exc()}")
        
        return Response({
            'success': False,
            'error': f'Erreur lors de la création de l\'alerte: {str(e)}'
        }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)
        
        
@api_view(['GET'])
@permission_classes([permissions.IsAuthenticated])
def mobile_alert_history(request):
    """
    Récupérer l'historique des alertes pour l'utilisateur connecté
    """
    try:
        if not hasattr(request.user, 'client'):
            return Response({
                'success': False,
                'error': 'Aucun profil client associé'
            }, status=status.HTTP_400_BAD_REQUEST)
        
        alerts = Alert.objects.filter(client=request.user.client).order_by('-created_at')
        serializer = AlertSerializer(alerts, many=True)
        
        return Response({
            'success': True,
            'data': serializer.data,
            'count': alerts.count()
        })
        
    except Exception as e:
        return Response({
            'success': False,
            'error': f'Erreur lors de la récupération de l\'historique: {str(e)}'
        }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)

@api_view(['GET'])
@permission_classes([permissions.IsAuthenticated])
def mobile_alert_detail(request, alert_id):
    """
    Détails d'une alerte spécifique
    """
    try:
        if not hasattr(request.user, 'client'):
            return Response({
                'success': False,
                'error': 'Aucun profil client associé'
            }, status=status.HTTP_400_BAD_REQUEST)
        
        try:
            alert = Alert.objects.get(id=alert_id, client=request.user.client)
        except Alert.DoesNotExist:
            return Response({
                'success': False,
                'error': 'Alerte non trouvée'
            }, status=status.HTTP_404_NOT_FOUND)
        
        alert_serializer = AlertSerializer(alert)
        responses = AlertResponse.objects.filter(alert=alert)
        communications = CommunicationLog.objects.filter(alert=alert)
        
        response_serializer = AlertResponseSerializer(responses, many=True)
        communication_serializer = CommunicationLogSerializer(communications, many=True)
        
        return Response({
            'success': True,
            'data': {
                'alert': alert_serializer.data,
                'responses': response_serializer.data,
                'communications': communication_serializer.data
            }
        })
        
    except Exception as e:
        return Response({
            'success': False,
            'error': f'Erreur lors de la récupération des détails: {str(e)}'
        }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)

@api_view(['POST'])
@permission_classes([permissions.IsAuthenticated])
def mobile_cancel_alert(request, alert_id):
    """
    Annuler une alerte
    """
    try:
        if not hasattr(request.user, 'client'):
            return Response({
                'success': False,
                'error': 'Aucun profil client associé'
            }, status=status.HTTP_400_BAD_REQUEST)
        
        try:
            alert = Alert.objects.get(id=alert_id, client=request.user.client)
        except Alert.DoesNotExist:
            return Response({
                'success': False,
                'error': 'Alerte non trouvée'
            }, status=status.HTTP_404_NOT_FOUND)
        
        if alert.status == 'cancelled':
            return Response({
                'success': False,
                'error': 'Cette alerte est déjà annulée'
            }, status=status.HTTP_400_BAD_REQUEST)
        
        alert.status = 'cancelled'
        alert.save()
        
        # Log de l'annulation
        CommunicationLog.objects.create(
            alert=alert,
            communication_type='app_message',
            message='Alerte annulée par l\'utilisateur depuis l\'application mobile',
            is_outgoing=False
        )
        
        serializer = AlertSerializer(alert)
        
        return Response({
            'success': True,
            'message': 'Alerte annulée avec succès',
            'data': serializer.data
        })
        
    except Exception as e:
        return Response({
            'success': False,
            'error': f'Erreur lors de l\'annulation: {str(e)}'
        }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)
        
        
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