from rest_framework import serializers
from .models import Alert, AlertResponse, CommunicationLog
from devices.models import Device
from clients.models import Client


class AlertSerializer(serializers.ModelSerializer):
    client_name = serializers.CharField(source='client.get_full_name', read_only=True)
    client_phone = serializers.CharField(source='client.telephone', read_only=True)
    
    class Meta:
        model = Alert
        fields = [
            'id',
            'client',
            'client_name',
            'client_phone',
            'device',
            'alert_type',
            'status',
            'description',
            'latitude',
            'longitude',
            'location_address',
            'created_at',
            'acknowledged_at',
            'resolved_at'
        ]
        read_only_fields = ['id', 'created_at', 'acknowledged_at', 'resolved_at']

# alerts/serializers.py - CORRECTION
# alerts/serializers.py - VERSION CORRIGÉE
class MobileAlertCreateSerializer(serializers.ModelSerializer):
    class Meta:
        model = Alert
        fields = [
            'alert_type',
            'description',
            'latitude',
            'longitude',
            'location_address'
        ]
    
    def create(self, validated_data):
        # Récupérer le client du contexte
        client = self.context.get('client')
        request = self.context.get('request')
        
        print(f"=== SERIALIZER CREATE ===")
        print(f"Client: {client}")
        print(f"Client type: {type(client)}")
        
        # CORRECTION: Si pas de client dans le contexte, utiliser request.user
        if not client and request:
            client = request.user
            print(f"Client from request.user: {client}")
        
        if not client:
            raise serializers.ValidationError("Aucun client trouvé pour créer l'alerte")
        
        # Vérifier que client est bien un Client
        from clients.models import Client
        if not isinstance(client, Client):
            raise serializers.ValidationError(f"Type d'utilisateur invalide: {type(client)}")
        
        print(f"✅ Création alerte pour client: {client.firstname} {client.lastname}")
        
        # Créer l'alerte avec le client
        alert = Alert.objects.create(
            client=client,  # client EST le Client directement
            **validated_data
        )
        
        print(f"✅ Alerte créée avec ID: {alert.id}")
        return alert

class AlertResponseSerializer(serializers.ModelSerializer):
    operator_name = serializers.CharField(source='operator.get_full_name', read_only=True)
    
    class Meta:
        model = AlertResponse
        fields = [
            'id',
            'alert',
            'operator',
            'operator_name',
            'response_type',
            'service_type',
            'message',
            'contact_notified',
            'is_completed',
            'notes',
            'created_at'
        ]
        read_only_fields = ['id', 'created_at']

class CommunicationLogSerializer(serializers.ModelSerializer):
    class Meta:
        model = CommunicationLog
        fields = [
            'id',
            'alert',
            'operator',
            'communication_type',
            'message',
            'duration',
            'is_outgoing',
            'created_at'
        ]
        read_only_fields = ['id', 'created_at']
    

# GESTION DES DEVICES PHYSIQUE ESP32 - CORRIGÉ
class ESP32AlertCreateSerializer(serializers.ModelSerializer):
    device_id = serializers.CharField(write_only=True)
    client_id = serializers.IntegerField(write_only=True)
    
    class Meta:
        model = Alert
        fields = [
            'device_id',
            'client_id',
            'alert_type',
            'description',
            'latitude',
            'longitude',
            'location_address'
        ]
    
    def validate_device_id(self, value):
        """Valider que le device existe"""
        try:
            device = Device.objects.get(device_id=value)
            return value
        except Device.DoesNotExist:
            raise serializers.ValidationError("Device non trouvé")
    
    def validate_client_id(self, value):
        """Valider que le client existe"""
        try:
            client = Client.objects.get(id=value)
            return value
        except Client.DoesNotExist:
            raise serializers.ValidationError("Client non trouvé")
    
    def create(self, validated_data):
        device_id = validated_data.pop('device_id')
        client_id = validated_data.pop('client_id')
        
        # Récupérer les objets
        device = Device.objects.get(device_id=device_id)
        client = Client.objects.get(id=client_id)
        
        # Vérifier que le device est assigné au client (utiliser assigned_to au lieu de client)
        if device.assigned_to != client:
            raise serializers.ValidationError("Ce device n'est pas assigné à ce client")
        
        # Créer l'alerte
        alert = Alert.objects.create(
            device=device,
            client=client,
            **validated_data
        )
        
        return alert

class ESP32AlertResponseSerializer(serializers.Serializer):
    """Serializer pour la réponse à l'ESP32"""
    alert_id = serializers.IntegerField()
    status = serializers.CharField()
    message = serializers.CharField()
    needs_action = serializers.BooleanField(default=False)
    timestamp = serializers.DateTimeField()