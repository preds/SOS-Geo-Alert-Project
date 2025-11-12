# clients/backends.py
from django.contrib.auth.backends import BaseBackend
from django.db.models import Q
from .models import Client

class ClientAuthBackend(BaseBackend):
    def authenticate(self, request, username=None, password=None, **kwargs):
        """
        Authentification pour les clients (application mobile)
        Permet l'authentification par email ou téléphone
        """
        if username is None:
            return None
        
        try:
            # Chercher le client par email OU téléphone
            client = Client.objects.get(
                Q(email=username) | Q(telephone=username)
            )
        except Client.DoesNotExist:
            # Aucun client trouvé avec cet email/téléphone
            return None
        except Client.MultipleObjectsReturned:
            # Cas rare où le même email/téléphone existe pour plusieurs clients
            client = Client.objects.filter(
                Q(email=username) | Q(telephone=username)
            ).first()

        # Vérifier si c'est la première connexion
        if client and client.first_login:
            # Pour la première connexion, on ne peut pas s'authentifier normalement
            # On retourne None pour forcer l'utilisation du processus first-login
            return None
        
        # Authentification normale - vérifier le mot de passe
        if client and client.check_password(password) and self.user_can_authenticate(client):
            return client
        
        return None

    def get_user(self, user_id):
        """
        Récupérer un client par son ID
        """
        try:
            return Client.objects.get(pk=user_id)
        except Client.DoesNotExist:
            return None

    def user_can_authenticate(self, user):
        """
        Vérifier si l'utilisateur peut s'authentifier
        """
        return user.is_active