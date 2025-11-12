# clients/backends.py
from django.contrib.auth.backends import ModelBackend
from django.contrib.auth import get_user_model
from django.db.models import Q

class ClientAuthBackend(ModelBackend):
    def authenticate(self, request, username=None, password=None, **kwargs):
        UserModel = get_user_model()
        
        if username is None:
            username = kwargs.get(UserModel.USERNAME_FIELD)
        
        try:
            # Chercher par email ou téléphone
            user = UserModel.objects.get(
                Q(email=username) | Q(telephone=username)
            )
        except UserModel.DoesNotExist:
            return None
        except UserModel.MultipleObjectsReturned:
            user = UserModel.objects.filter(
                Q(email=username) | Q(telephone=username)
            ).first()

        # Vérifier si c'est la première connexion (pas de mot de passe défini)
        if user and user.first_login:
            # Pour la première connexion, on ne peut pas s'authentifier normalement
            # On retourne None pour forcer l'utilisation de first-login
            return None
        
        # Authentification normale
        if user and user.check_password(password) and self.user_can_authenticate(user):
            return user
        
        return None