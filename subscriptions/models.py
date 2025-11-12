from django.db import models
from django.utils import timezone
from django.core.exceptions import ValidationError
from clients.models import Client

class SubscriptionPlan(models.Model):
    PLAN_TYPES = [
        ('basic', 'Formule de base'),
        ('medical', 'Formule médicale'),
    ]
    
    name = models.CharField(max_length=100, verbose_name="Nom de la formule")
    plan_type = models.CharField(max_length=20, choices=PLAN_TYPES, verbose_name="Type de formule")
    price = models.DecimalField(max_digits=10, decimal_places=2, verbose_name="Prix")
    duration_days = models.IntegerField(default=365, verbose_name="Durée en jours")
    
    # Fonctionnalités incluses
    includes_medical_tracking = models.BooleanField(default=False, verbose_name="Suivi médical inclus")
    max_emergency_contacts = models.IntegerField(default=4, verbose_name="Contacts d'urgence max")
    features = models.TextField(blank=True, help_text="Liste des fonctionnalités incluses")
    
    is_active = models.BooleanField(default=True, verbose_name="Actif")
    
    created_at = models.DateTimeField(default=timezone.now, null=True, blank=True)
    updated_at = models.DateTimeField(default=timezone.now, null=True, blank=True)

    
    class Meta:
        verbose_name = "Formule d'abonnement"
        verbose_name_plural = "Formules d'abonnement"
        ordering = ['price']
    
    def __str__(self):
        return f"{self.name} - {self.price}€"

class ClientSubscription(models.Model):
    STATUS_CHOICES = [
        ('active', 'Actif'),
        ('expired', 'Expiré'),
        ('cancelled', 'Annulé'),
        ('suspended', 'Suspendu'),
        ('pending', 'En attente'),
    ]
    
    PAYMENT_STATUS_CHOICES = [
        ('paid', 'Payé'),
        ('pending', 'En attente'),
        ('failed', 'Échec'),
        ('refunded', 'Remboursé'),
    ]
    
    client = models.ForeignKey(Client, on_delete=models.CASCADE, related_name='client_subscriptions')
    plan = models.ForeignKey(SubscriptionPlan, on_delete=models.PROTECT, verbose_name="Formule")
    
    # Période d'abonnement
    start_date = models.DateField(verbose_name="Date de début")
    end_date = models.DateField(verbose_name="Date de fin")
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='pending', verbose_name="Statut")
    
    # Paiement
    payment_status = models.CharField(max_length=20, choices=PAYMENT_STATUS_CHOICES, default='pending', verbose_name="Statut paiement")
    payment_date = models.DateTimeField(null=True, blank=True, verbose_name="Date de paiement")
    transaction_id = models.CharField(max_length=100, blank=True, verbose_name="ID transaction")
    
    # Configuration
    auto_renew = models.BooleanField(default=True, verbose_name="Renouvellement automatique")
    notify_before_expiry = models.BooleanField(default=True, verbose_name="Notification avant expiration")
    
    # Métadonnées
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        verbose_name = "Abonnement client"
        verbose_name_plural = "Abonnements clients"
        ordering = ['-created_at']
        indexes = [
            models.Index(fields=['status', 'end_date']),
            models.Index(fields=['client', 'status']),
        ]
    
    def __str__(self):
        return f"{self.client} - {self.plan.name} ({self.status})"
    
    def clean(self):
        if self.start_date and self.end_date:
            if self.end_date <= self.start_date:
                raise ValidationError("La date de fin doit être après la date de début.")
    
    def save(self, *args, **kwargs):
        self.clean()
        super().save(*args, **kwargs)
    
    @property
    def is_active(self):
        """Vérifie si l'abonnement est actif"""
        today = timezone.now().date()
        return (self.status == 'active' and 
                self.start_date <= today <= self.end_date and
                self.payment_status == 'paid')
    
    @property
    def days_remaining(self):
        """Nombre de jours restants"""
        today = timezone.now().date()
        if today > self.end_date:
            return 0
        return (self.end_date - today).days
    
    @property
    def progress_percentage(self):
        """Pourcentage de progression de l'abonnement"""
        total_days = (self.end_date - self.start_date).days
        days_passed = (timezone.now().date() - self.start_date).days
        return min(100, max(0, int((days_passed / total_days) * 100)))
    
    def activate(self):
        """Activer l'abonnement"""
        if self.payment_status == 'paid':
            self.status = 'active'
            self.save()
            return True
        return False
    
    def suspend(self):
        """Suspendre l'abonnement"""
        self.status = 'suspended'
        self.save()
    
    def cancel(self):
        """Annuler l'abonnement"""
        self.status = 'cancelled'
        self.auto_renew = False
        self.save()

class SubscriptionHistory(models.Model):
    ACTION_CHOICES = [
        ('created', 'Créé'),
        ('activated', 'Activé'),
        ('suspended', 'Suspendu'),
        ('cancelled', 'Annulé'),
        ('renewed', 'Renouvelé'),
        ('payment_success', 'Paiement réussi'),
        ('payment_failed', 'Paiement échoué'),
    ]
    
    subscription = models.ForeignKey(ClientSubscription, on_delete=models.CASCADE, related_name='history')
    action = models.CharField(max_length=20, choices=ACTION_CHOICES)
    description = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        verbose_name = "Historique d'abonnement"
        verbose_name_plural = "Historiques d'abonnements"
        ordering = ['-created_at']
    
    def __str__(self):
        return f"{self.subscription} - {self.action}"

# Signals pour la gestion automatique
from django.db.models.signals import post_save, pre_save
from django.dispatch import receiver

@receiver(pre_save, sender=ClientSubscription)
def update_subscription_status(sender, instance, **kwargs):
    """Mettre à jour automatiquement le statut en fonction des dates"""
    today = timezone.now().date()
    
    if instance.status != 'cancelled' and instance.status != 'suspended':
        if instance.end_date < today:
            instance.status = 'expired'
        elif instance.start_date <= today <= instance.end_date and instance.payment_status == 'paid':
            instance.status = 'active'

@receiver(post_save, sender=ClientSubscription)
def create_subscription_history(sender, instance, created, **kwargs):
    """Créer une entrée d'historique pour chaque changement"""
    if created:
        action = 'created'
        description = f"Abonnement créé pour la formule {instance.plan.name}"
    else:
        action = 'activated' if instance.status == 'active' else instance.status
        description = f"Statut changé à {instance.get_status_display()}"
    
    SubscriptionHistory.objects.create(
        subscription=instance,
        action=action,
        description=description
    )