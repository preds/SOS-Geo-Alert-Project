# clients/serializers.py
from rest_framework import serializers
from django.contrib.auth import authenticate
from .models import Client

class ClientSerializer(serializers.ModelSerializer):
    first_login = serializers.BooleanField(read_only=True)  # Ajouter ce champ
    
    class Meta:
        model = Client
        fields = ['id', 'email', 'telephone', 'firstname', 'lastname', 'date_naissance', 'first_login']

class ClientLoginSerializer(serializers.Serializer):
    login = serializers.CharField(required=True)
    password = serializers.CharField(required=True)

    def validate(self, attrs):
        login = attrs.get('login')
        password = attrs.get('password')

        if login and password:
            # Trouver le client d'abord
            client = None
            if '@' in login:
                try:
                    client = Client.objects.get(email=login)
                except Client.DoesNotExist:
                    pass
            else:
                try:
                    client = Client.objects.get(telephone=login)
                except Client.DoesNotExist:
                    pass

            if not client:
                raise serializers.ValidationError("Aucun compte trouvé avec ces identifiants.")

            # Vérifier si c'est la première connexion
            if client.first_login:
                raise serializers.ValidationError(
                    "Première connexion. Veuillez définir votre mot de passe via l'écran de première connexion."
                )

            # CORRECTION : Authentification directe avec check_password
            if client.check_password(password):
                if not client.is_active:
                    raise serializers.ValidationError("Ce compte est désactivé.")
                attrs['user'] = client
                return attrs
            else:
                raise serializers.ValidationError("Mot de passe incorrect.")
        else:
            raise serializers.ValidationError("Login et mot de passe requis.")

class FirstLoginSerializer(serializers.Serializer):
    login = serializers.CharField(required=True)
    new_password = serializers.CharField(required=True, min_length=8, write_only=True)
    confirm_password = serializers.CharField(required=True, write_only=True)

    def validate(self, attrs):
        login = attrs.get('login')
        new_password = attrs.get('new_password')
        confirm_password = attrs.get('confirm_password')

        if new_password != confirm_password:
            raise serializers.ValidationError("Les mots de passe ne correspondent pas.")

        # Trouver le client
        client = None
        if '@' in login:
            try:
                client = Client.objects.get(email=login)
            except Client.DoesNotExist:
                raise serializers.ValidationError("Aucun compte trouvé avec cet email.")
        else:
            try:
                client = Client.objects.get(telephone=login)
            except Client.DoesNotExist:
                raise serializers.ValidationError("Aucun compte trouvé avec ce téléphone.")

        if not client.first_login:
            raise serializers.ValidationError("Le mot de passe a déjà été défini pour ce compte.")

        attrs['client'] = client
        return attrs

class ChangePasswordSerializer(serializers.Serializer):
    old_password = serializers.CharField(required=True)
    new_password = serializers.CharField(required=True, min_length=8)
    confirm_password = serializers.CharField(required=True)

    def validate(self, attrs):
        new_password = attrs.get('new_password')
        confirm_password = attrs.get('confirm_password')

        if new_password != confirm_password:
            raise serializers.ValidationError("Les nouveaux mots de passe ne correspondent pas.")

        return attrs

class ResetPasswordSerializer(serializers.Serializer):
    login = serializers.CharField(required=True)

    def validate(self, attrs):
        login = attrs.get('login')
        
        # Vérifier si le client existe
        client = None
        if '@' in login:
            try:
                client = Client.objects.get(email=login)
            except Client.DoesNotExist:
                raise serializers.ValidationError("Aucun compte trouvé avec cet email.")
        else:
            try:
                client = Client.objects.get(telephone=login)
            except Client.DoesNotExist:
                raise serializers.ValidationError("Aucun compte trouvé avec ce téléphone.")

        attrs['client'] = client
        return attrs