from django.db import models
from .country_data import COUNTRY_CHOICES
from devices.models import Device

class Client(models.Model):
    BLOOD_TYPE_CHOICES = [
        ('', 'Inconnu'),
        ('A+', 'A+'), ('A-', 'A-'),
        ('B+', 'B+'), ('B-', 'B-'),
        ('AB+', 'AB+'), ('AB-', 'AB-'),
        ('O+', 'O+'), ('O-', 'O-'),
    ]

    # Informations personnelles
    firstname = models.CharField(max_length=100, verbose_name="Prénom")
    lastname = models.CharField(max_length=100, verbose_name="Nom")
    email = models.EmailField(blank=True)
    telephone = models.CharField(max_length=20, blank=True)
    date_naissance = models.DateField(null=True, blank=True, verbose_name="Date de naissance")
    
    # Appareil attribué
    appareil = models.ForeignKey(
        Device, 
        on_delete=models.SET_NULL, 
        null=True, 
        blank=True, 
        verbose_name="Appareil attribué"
    )
     
    # Localisation
    adresse = models.TextField(blank=True, verbose_name="Adresse")
    ville = models.CharField(max_length=100, blank=True, verbose_name="Ville")
    code_postal = models.CharField(max_length=20, blank=True, verbose_name="Code postal")
    pays = models.CharField(max_length=100, blank=True, choices=COUNTRY_CHOICES, verbose_name="Pays")
    coordonnees_gps = models.CharField(max_length=100, blank=True, verbose_name="Coordonnées GPS")

    # Santé
    groupe_sanguin = models.CharField(max_length=3, choices=BLOOD_TYPE_CHOICES, blank=True, verbose_name="Groupe sanguin")
    allergies = models.TextField(blank=True, verbose_name="Allergies")
    notes_medicales = models.TextField(blank=True, verbose_name="Notes médicales")
    consentement_sante = models.BooleanField(default=False, verbose_name="Consentement santé")

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = "Client"
        verbose_name_plural = "Clients"

    def __str__(self):
        return f"{self.firstname} {self.lastname}"


class ContactUrgence(models.Model):
    LIEN_PARENTE_CHOICES = [
        ("", "Sélectionnez un lien"),
        ("conjoint", "Conjoint(e)"),
        ("pere", "Père"),
        ("mere", "Mère"),
        ("enfant", "Enfant"),
        ("frere", "Frère"),
        ("soeur", "Sœur"),
        ("voisin", "Voisin(e)"),
        ("proche", "Proche"),
        ("autre", "Autre"),
    ]

    client = models.ForeignKey(Client, on_delete=models.CASCADE, related_name='contacts_urgence')
    firstname = models.CharField(max_length=100, verbose_name="Prénom")
    lastname = models.CharField(max_length=100, verbose_name="Nom")
    lien_parente = models.CharField(max_length=50, choices=LIEN_PARENTE_CHOICES, verbose_name="Lien de parenté")
    telephone = models.CharField(max_length=20, verbose_name="Téléphone")
    prioritaire = models.BooleanField(default=False, verbose_name="Contact prioritaire")

    class Meta:
        verbose_name = "Contact d'urgence"
        verbose_name_plural = "Contacts d'urgence"
        ordering = ['-prioritaire', 'firstname', 'lastname']

    def __str__(self):
        return f"{self.firstname} {self.lastname} ({self.lien_parente})"
