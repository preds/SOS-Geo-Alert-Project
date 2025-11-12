# clients/api_views.py
from rest_framework import status
from rest_framework.decorators import api_view, permission_classes
from rest_framework.response import Response
from rest_framework.permissions import AllowAny, IsAuthenticated
from rest_framework_simplejwt.tokens import RefreshToken
from django.contrib.auth import update_session_auth_hash
from .models import Client
from .serializers import (
    ClientLoginSerializer, 
    FirstLoginSerializer,
    ChangePasswordSerializer,
    ResetPasswordSerializer,
    ClientSerializer
)

# VOTRE FONCTION check_first_login EXISTE DÉJÀ - ELLE EST CORRECTE
@api_view(['POST'])
@permission_classes([AllowAny])
def check_first_login(request):
    """API pour vérifier si c'est la première connexion"""
    login = request.data.get('login')
    
    if not login:
        return Response({'error': 'Login requis'}, status=status.HTTP_400_BAD_REQUEST)
    
    try:
        # Chercher le client par email ou téléphone
        if '@' in login:
            client = Client.objects.get(email=login)
        else:
            client = Client.objects.get(telephone=login)
        
        return Response({
            'first_login': client.first_login,
            'user_exists': True,
            'client': {
                'id': client.id,
                'firstname': client.firstname,
                'lastname': client.lastname,
                'email': client.email,
                'telephone': client.telephone
            }
        })
    
    except Client.DoesNotExist:
        return Response({
            'user_exists': False,
            'first_login': False,
            'error': 'Aucun compte trouvé avec ces identifiants'
        }, status=status.HTTP_404_NOT_FOUND)
    except Client.MultipleObjectsReturned:
        # En cas de doublon (normalement impossible avec les contraintes d'unicité)
        if '@' in login:
            client = Client.objects.filter(email=login).first()
        else:
            client = Client.objects.filter(telephone=login).first()
        
        return Response({
            'first_login': client.first_login,
            'user_exists': True,
            'client': {
                'id': client.id,
                'firstname': client.firstname,
                'lastname': client.lastname,
                'email': client.email,
                'telephone': client.telephone
            }
        })

@api_view(['POST'])
@permission_classes([AllowAny])
def first_login_set_password(request):
    """Définir le mot de passe lors de la première connexion"""
    serializer = FirstLoginSerializer(data=request.data)
    
    if serializer.is_valid():
        client = serializer.validated_data['client']
        new_password = serializer.validated_data['new_password']
        
        # Vérifier que c'est bien la première connexion
        if not client.first_login:
            return Response(
                {'error': 'Le mot de passe a déjà été défini pour ce compte'}, 
                status=status.HTTP_400_BAD_REQUEST
            )
        
        # Définir le nouveau mot de passe
        client.set_password(new_password)
        client.first_login = False  # Marquer que le mot de passe est maintenant défini
        client.save()
        
        # Authentifier l'utilisateur après la définition du mot de passe
        refresh = RefreshToken.for_user(client)
        
        return Response({
            'message': 'Mot de passe défini avec succès',
            'refresh': str(refresh),
            'access': str(refresh.access_token),
            'user': ClientSerializer(client).data
        })
    
    return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

@api_view(['POST'])
@permission_classes([AllowAny])
def client_login(request):
    """Connexion normale avec mot de passe"""
    serializer = ClientLoginSerializer(data=request.data, context={'request': request})
    
    if serializer.is_valid():
        user = serializer.validated_data['user']
        
        # Vérifier que ce n'est pas une première connexion
        if user.first_login:
            return Response(
                {'error': 'Première connexion. Veuillez définir votre mot de passe.'}, 
                status=status.HTTP_400_BAD_REQUEST
            )
        
        # Générer les tokens JWT
        refresh = RefreshToken.for_user(user)
        
        return Response({
            'message': 'Connexion réussie',
            'refresh': str(refresh),
            'access': str(refresh.access_token),
            'user': ClientSerializer(user).data
        })
    
    return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

@api_view(['POST'])
@permission_classes([IsAuthenticated])
def change_password(request):
    """Changer le mot de passe (utilisateur connecté)"""
    serializer = ChangePasswordSerializer(data=request.data)
    
    if serializer.is_valid():
        client = request.user
        old_password = serializer.validated_data['old_password']
        new_password = serializer.validated_data['new_password']
        
        # Vérifier l'ancien mot de passe
        if not client.check_password(old_password):
            return Response(
                {'old_password': 'Ancien mot de passe incorrect'}, 
                status=status.HTTP_400_BAD_REQUEST
            )
        
        # Changer le mot de passe
        client.set_password(new_password)
        client.save()
        
        # Mettre à jour la session d'authentification
        update_session_auth_hash(request, client)
        
        return Response({'message': 'Mot de passe modifié avec succès'})
    
    return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

@api_view(['POST'])
@permission_classes([AllowAny])
def reset_password_request(request):
    """Demande de réinitialisation de mot de passe"""
    serializer = ResetPasswordSerializer(data=request.data)
    
    if serializer.is_valid():
        client = serializer.validated_data['client']
        
        # Réinitialiser le mot de passe et marquer pour première connexion
        client.set_unusable_password()
        client.first_login = True
        client.save()
        
        # Ici vous pouvez ajouter l'envoi d'email/SMS avec un lien de réinitialisation
        # Pour l'instant, on retourne simplement un message de succès
        
        return Response({
            'message': 'Mot de passe réinitialisé. Veuillez définir un nouveau mot de passe lors de votre prochaine connexion.'
        })
    
    return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

@api_view(['POST'])
@permission_classes([IsAuthenticated])
def admin_reset_password(request, client_id):
    """Réinitialisation de mot de passe par un administrateur"""
    # Vérifier que l'utilisateur est admin
    if not request.user.is_staff and not request.user.is_superuser:
        return Response(
            {'error': 'Permission refusée'}, 
            status=status.HTTP_403_FORBIDDEN
        )
    
    try:
        client = Client.objects.get(id=client_id)
        
        # Réinitialiser le mot de passe et marquer pour première connexion
        client.set_unusable_password()
        client.first_login = True
        client.save()
        
        return Response({
            'message': f'Mot de passe réinitialisé pour {client.firstname} {client.lastname}. L\'utilisateur devra définir un nouveau mot de passe lors de sa prochaine connexion.'
        })
    
    except Client.DoesNotExist:
        return Response(
            {'error': 'Client non trouvé'}, 
            status=status.HTTP_404_NOT_FOUND
        )

@api_view(['GET'])
@permission_classes([IsAuthenticated])
def get_profile(request):
    """Récupérer le profil de l'utilisateur connecté"""
    return Response(ClientSerializer(request.user).data)

@api_view(['PUT'])
@permission_classes([IsAuthenticated])
def update_profile(request):
    """Mettre à jour le profil de l'utilisateur connecté"""
    client = request.user
    serializer = ClientSerializer(client, data=request.data, partial=True)
    
    if serializer.is_valid():
        serializer.save()
        return Response({
            'message': 'Profil mis à jour avec succès',
            'user': serializer.data
        })
    
    return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)