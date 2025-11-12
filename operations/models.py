from django.db import models
from django.contrib.auth.models import User

class OperatorShift(models.Model):
    operator = models.ForeignKey(User, on_delete=models.CASCADE, limit_choices_to={'groups__name': 'Operators'})
    start_time = models.DateTimeField()
    end_time = models.DateTimeField()
    is_active = models.BooleanField(default=True)
    
    class Meta:
        verbose_name = "Shift opérateur"
        verbose_name_plural = "Shifts opérateurs"
    
    def __str__(self):
        return f"Shift {self.operator.username} - {self.start_time}"

class Intervention(models.Model):
    STATUS_CHOICES = [
        ('dispatched', 'Déployés'),
        ('on_site', 'Sur place'),
        ('completed', 'Terminée'),
        ('cancelled', 'Annulée'),
    ]
    
    alert = models.OneToOneField('alerts.Alert', on_delete=models.CASCADE, related_name='intervention')
    service_type = models.CharField(max_length=20, choices=[
        ('ambulance', 'Ambulance'),
        ('police', 'Police'),
        ('firefighters', 'Pompiers'),
        ('other', 'Autre'),
    ])
    
    # Informations détaillées
    service_details = models.TextField(blank=True)
    estimated_arrival = models.DateTimeField(null=True, blank=True)
    actual_arrival = models.DateTimeField(null=True, blank=True)
    completion_time = models.DateTimeField(null=True, blank=True)
    
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='dispatched')
    notes = models.TextField(blank=True)
    
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        verbose_name = "Intervention"
        verbose_name_plural = "Interventions"