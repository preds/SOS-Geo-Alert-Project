from django.db import models

class Device(models.Model):
    DEVICE_TYPES = [
        ('watch', 'Montre connectée'),
        ('boitier', 'Boitier domicile'),
        ('mobile_app', 'Application mobile'),
        ('other', 'Autre'),
    ]
    
    STATUS_CHOICES = [
        ('active', 'Actif'),
        ('inactive', 'Inactif'),
        ('maintenance', 'En maintenance'),
        ('retired', 'Retiré'),
    ]
    
    CONNECTION_STATUS = [
        ('online', 'En ligne'),
        ('offline', 'Hors ligne'),
        ('low_battery', 'Batterie faible'),
        ('no_signal', 'Pas de signal'),
    ]
    
    # Informations de base
    name = models.CharField(max_length=100, verbose_name="Nom de l'appareil")
    device_id = models.CharField(max_length=50, unique=True, verbose_name="ID de l'appareil")
    device_type = models.CharField(max_length=20, choices=DEVICE_TYPES, verbose_name="Type d'appareil")
    model = models.CharField(max_length=100, blank=True, verbose_name="Modèle")
    serial_number = models.CharField(max_length=100, blank=True, verbose_name="Numéro de série")
    
    # Statut et état
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='inactive')
    connection_status = models.CharField(max_length=20, choices=CONNECTION_STATUS, default='offline')
    
    # Assignation
    assigned_to = models.ForeignKey(
        'clients.Client',
        on_delete=models.SET_NULL, 
        null=True, 
        blank=True, 
        verbose_name="Assigné à",
        related_name='devices'
    )
    
    # Données techniques pour la téléassistance
    battery_level = models.IntegerField(
        null=True, 
        blank=True, 
        verbose_name="Niveau de batterie (%)",
        help_text="Niveau de batterie en pourcentage"
    )
    gps_enabled = models.BooleanField(
        default=True,
        verbose_name="GPS activé",
        help_text="Le dispositif peut-il utiliser la géolocalisation ?"
    )
    sos_button_enabled = models.BooleanField(
        default=True,
        verbose_name="Bouton SOS activé",
        help_text="Le bouton SOS est-il fonctionnel ?"
    )
    
    # Connexion et communication
    last_connection = models.DateTimeField(
        null=True, 
        blank=True, 
        verbose_name="Dernière connexion"
    )
    last_known_location = models.CharField(
        max_length=255, 
        blank=True, 
        verbose_name="Dernière position connue"
    )
    ip_address = models.GenericIPAddressField(
        null=True, 
        blank=True, 
        verbose_name="Adresse IP"
    )
    
    # Maintenance
    purchase_date = models.DateField(null=True, blank=True, verbose_name="Date d'achat")
    warranty_until = models.DateField(null=True, blank=True, verbose_name="Garantie jusqu'au")
    last_maintenance = models.DateField(null=True, blank=True, verbose_name="Dernière maintenance")
    next_maintenance = models.DateField(null=True, blank=True, verbose_name="Prochaine maintenance")
    
    # Configuration
    firmware_version = models.CharField(max_length=50, blank=True, verbose_name="Version du firmware")
    signal_strength = models.IntegerField(
        null=True, 
        blank=True, 
        verbose_name="Force du signal",
        help_text="Force du signal en pourcentage (0-100)"
    )
    
    # Métadonnées
    notes = models.TextField(blank=True, verbose_name="Notes")
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        verbose_name = "Appareil"
        verbose_name_plural = "Appareils"
        ordering = ['name', 'device_id']
        indexes = [
            models.Index(fields=['device_id']),
            models.Index(fields=['status']),
            models.Index(fields=['assigned_to']),
            models.Index(fields=['last_connection']),
        ]
    
    def __str__(self):
        return f"{self.name} ({self.device_id})"
    
    @property
    def is_online(self):
        """Vérifie si l'appareil est en ligne"""
        return self.connection_status == 'online'
    
    @property
    def needs_maintenance(self):
        """Vérifie si l'appareil a besoin de maintenance"""
        if self.next_maintenance:
            from django.utils import timezone
            return self.next_maintenance <= timezone.now().date()
        return False
    
    @property
    def client_name(self):
        """Retourne le nom du client assigné"""
        return self.assigned_to.__str__() if self.assigned_to else "Non assigné"
    
    @property
    def battery_status(self):
        """Retourne le statut de la batterie"""
        if self.battery_level is None:
            return "Inconnu"
        elif self.battery_level >= 70:
            return "Élevée"
        elif self.battery_level >= 30:
            return "Moyenne"
        else:
            return "Faible"
    
    def update_connection_status(self, status, battery_level=None, location=None):
        """Met à jour le statut de connexion de l'appareil"""
        from django.utils import timezone
        
        self.connection_status = status
        self.last_connection = timezone.now()
        
        if battery_level is not None:
            self.battery_level = battery_level
            
        if location:
            self.last_known_location = location
            
        self.save()