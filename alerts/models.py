from django.db import models
from django.contrib.auth.models import User
from clients.models import Client
from devices.models import Device

class Alert(models.Model):
    URGENCY_TYPES = [
        ('medical', 'Urgence médicale'),
        ('security', 'Urgence sécuritaire'),
        ('domestic', 'Problème domestique'),
        ('other', 'Autre'),
    ]
    
    STATUS_CHOICES = [
        ('pending', 'En attente'),
        ('in_progress', 'En cours'),
        ('resolved', 'Résolue'),
        ('cancelled', 'Annulée'),
    ]
    
    # Relations
    client = models.ForeignKey(Client, on_delete=models.CASCADE, related_name='alerts')
    device = models.ForeignKey(Device, on_delete=models.SET_NULL, null=True, blank=True)
    operator = models.ForeignKey(
        User, 
        on_delete=models.SET_NULL, 
        null=True, 
        blank=True, 
        limit_choices_to={'groups__name': 'Operators'}
    )
    
    # Informations de base
    alert_type = models.CharField(max_length=20, choices=URGENCY_TYPES, default='medical')
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='pending')
    description = models.TextField(blank=True)
    
    # Localisation
    latitude = models.DecimalField(max_digits=9, decimal_places=6, null=True, blank=True)
    longitude = models.DecimalField(max_digits=9, decimal_places=6, null=True, blank=True)
    location_address = models.TextField(blank=True)
    
    # Timestamps
    created_at = models.DateTimeField(auto_now_add=True)
    acknowledged_at = models.DateTimeField(null=True, blank=True)
    resolved_at = models.DateTimeField(null=True, blank=True)
    
    class Meta:
        verbose_name = "Alerte"
        verbose_name_plural = "Alertes"
        ordering = ['-created_at']
    
    def __str__(self):
        return f"Alerte {self.id} - {self.client}"

class AlertResponse(models.Model):
    RESPONSE_TYPES = [
        ('call', 'Appel'),
        ('message', 'Message'),
        ('dispatch', 'Envoi de secours'),
        ('info', 'Information'),
    ]
    
    SERVICE_TYPES = [
        ('ambulance', 'Ambulance'),
        ('police', 'Police'),
        ('firefighters', 'Pompiers'),
        ('family', 'Famille/Contact'),
        ('other', 'Autre'),
    ]
    
    alert = models.ForeignKey(Alert, on_delete=models.CASCADE, related_name='responses')
    operator = models.ForeignKey(User, on_delete=models.SET_NULL, null=True)
    response_type = models.CharField(max_length=20, choices=RESPONSE_TYPES)
    service_type = models.CharField(max_length=20, choices=SERVICE_TYPES, blank=True)
    
    # Communication
    message = models.TextField(blank=True)
    contact_notified = models.ForeignKey(
        'clients.ContactUrgence', 
        on_delete=models.SET_NULL, 
        null=True, 
        blank=True
    )
    
    # Statut
    is_completed = models.BooleanField(default=False)
    notes = models.TextField(blank=True)
    
    created_at = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        verbose_name = "Réponse à l'alerte"
        verbose_name_plural = "Réponses aux alertes"
        ordering = ['-created_at']
    
    def __str__(self):
        return f"Réponse {self.id} pour Alerte {self.alert.id}"

class CommunicationLog(models.Model):
    COMMUNICATION_TYPES = [
        ('call', 'Appel vocal'),
        ('sms', 'SMS'),
        ('app_message', 'Message application'),
        ('email', 'Email'),
    ]
    
    alert = models.ForeignKey(Alert, on_delete=models.CASCADE, related_name='communications')
    operator = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True)
    communication_type = models.CharField(max_length=20, choices=COMMUNICATION_TYPES)
    
    # Contenu
    message = models.TextField(blank=True)
    duration = models.IntegerField(null=True, blank=True, help_text="Durée en secondes pour les appels")
    
    # Direction
    is_outgoing = models.BooleanField(default=True, help_text="Message sortant (vers le client)")
    
    created_at = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        verbose_name = "Log de communication"
        verbose_name_plural = "Logs de communication"
        ordering = ['created_at']
    
    def __str__(self):
        return f"Communication {self.id} - {self.communication_type}"