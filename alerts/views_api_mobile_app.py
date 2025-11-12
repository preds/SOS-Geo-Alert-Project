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
        