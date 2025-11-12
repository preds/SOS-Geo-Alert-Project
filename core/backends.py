from django.contrib.auth.backends import ModelBackend
from django.contrib.auth.models import User
from django.db.models import Q

class EmailBackend(ModelBackend):
    def authenticate(self, request, username=None, password=None, **kwargs):
        try:
            # Chercher par username ou email
            user = User.objects.get(
                Q(username__iexact=username) | 
                Q(email__iexact=username)
            )
            
            # Vérifier le mot de passe d'abord
            if user.check_password(password):
                # Ensuite vérifier si l'utilisateur est actif
                if user.is_active:
                    return user
                else:
                    # Utilisateur existe mais est inactif
                    return None
            else:
                # Mot de passe incorrect
                return None
                
        except User.DoesNotExist:
            return None
        except User.MultipleObjectsReturned:
            # En cas de doublon, prendre le premier
            users = User.objects.filter(
                Q(username__iexact=username) | 
                Q(email__iexact=username)
            )
            for user in users:
                if user.check_password(password):
                    if user.is_active:
                        return user
            return None