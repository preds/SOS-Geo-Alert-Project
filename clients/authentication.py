# clients/authentication.py - VERSION COMPLÈTEMENT CORRIGÉE
from django.conf import settings
from rest_framework_simplejwt.authentication import JWTAuthentication
from rest_framework_simplejwt.exceptions import InvalidToken, AuthenticationFailed
from rest_framework_simplejwt.settings import api_settings
from .models import Client

class ClientJWTAuthentication(JWTAuthentication):
    def get_user(self, validated_token):
        try:
            # CORRECTION: Utiliser les settings de SimpleJWT
            user_id = validated_token[api_settings.USER_ID_CLAIM]
        except KeyError:
            raise InvalidToken('Token contained no recognizable user identification')

        try:
            # Utiliser votre modèle Client
            user = Client.objects.get(**{api_settings.USER_ID_FIELD: user_id})
        except Client.DoesNotExist:
            raise AuthenticationFailed('User not found', code='user_not_found')

        if not user.is_active:
            raise AuthenticationFailed('User is inactive', code='user_inactive')

        return user