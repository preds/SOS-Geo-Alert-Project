# clients/models.py
from django.db import models
from django.contrib.auth.models import AbstractBaseUser, BaseUserManager, PermissionsMixin
from django.utils import timezone
from .country_data import COUNTRY_CHOICES

class ClientManager(BaseUserManager):
    def create_user(self, email, telephone, password=None, **extra_fields):
        if not email and not telephone:
            raise ValueError('Au moins un email ou un téléphone doit être fourni')
        
        email = self.normalize_email(email) if email else None
        user = self.model(email=email, telephone=telephone, **extra_fields)
        
        if password:
            user.set_password(password)
        else:
            # Pour la première connexion, pas de mot de passe
            user.set_unusable_password()
            
        user.save(using=self._db)
        return user

    def create_superuser(self, email, telephone, password=None, **extra_fields):
        extra_fields.setdefault('is_staff', True)
        extra_fields.setdefault('is_superuser', True)
        return self.create_user(email, telephone, password, **extra_fields)

class Client(AbstractBaseUser, PermissionsMixin):
    BLOOD_TYPE_CHOICES = [
        ('', 'Inconnu'),
        ('A+', 'A+'), ('A-', 'A-'),
        ('B+', 'B+'), ('B-', 'B-'),
        ('AB+', 'AB+'), ('AB-', 'AB-'),
        ('O+', 'O+'), ('O-', 'O-'),
    ]

    # Informations d'authentification
    email = models.EmailField(blank=True, unique=True, null=True)
    telephone = models.CharField(max_length=20, blank=True, unique=True, null=True)
    is_active = models.BooleanField(default=True)
    is_staff = models.BooleanField(default=False)
    date_joined = models.DateTimeField(default=timezone.now)
    
    # Premier login flag
    first_login = models.BooleanField(default=True)

    # Informations personnelles
    firstname = models.CharField(max_length=100, verbose_name="Prénom")
    lastname = models.CharField(max_length=100, verbose_name="Nom")
    date_naissance = models.DateField(null=True, blank=True, verbose_name="Date de naissance")

    # Localisation
    adresse = models.TextField(blank=True, verbose_name="Adresse")
    ville = models.CharField(max_length=100, blank=True, verbose_name="Ville")
    code_postal = models.CharField(max_length=20, blank=True, verbose_name="Code postal")
    pays = models.CharField(max_length=100, blank=True, choices=COUNTRY_CHOICES, verbose_name="Pays")
    
    # Santé
    groupe_sanguin = models.CharField(max_length=3, choices=BLOOD_TYPE_CHOICES, blank=True, verbose_name="Groupe sanguin")
    allergies = models.TextField(blank=True, verbose_name="Allergies connues")
    notes_medicales = models.TextField(blank=True, verbose_name="Notes médicales importantes")
    consentement_sante = models.BooleanField(default=False, verbose_name="Consentement santé")

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    # Ajouter les related_name personnalisés pour éviter les conflits
    groups = models.ManyToManyField(
        'auth.Group',
        verbose_name='groups',
        blank=True,
        help_text='The groups this user belongs to. A user will get all permissions granted to each of their groups.',
        related_name="client_groups",  # Changé ici
        related_query_name="client",
    )
    user_permissions = models.ManyToManyField(
        'auth.Permission',
        verbose_name='user permissions',
        blank=True,
        help_text='Specific permissions for this user.',
        related_name="client_user_permissions",  # Changé ici
        related_query_name="client",
    )

    objects = ClientManager()

    USERNAME_FIELD = 'email'
    REQUIRED_FIELDS = ['telephone', 'firstname', 'lastname']

    class Meta:
        verbose_name = "Client"
        verbose_name_plural = "Clients"

    def __str__(self):
        return f"{self.firstname} {self.lastname}"
    
    def get_username(self):
        """Retourne l'email ou le téléphone comme username"""
        return self.email or self.telephone

    def has_usable_password(self):
        """Vérifie si l'utilisateur a défini un mot de passe"""
        return super().has_usable_password() and not self.first_login

    # Propriété pour récupérer l'appareil principal (le premier)
    @property
    def appareil_principal(self):
        return self.devices.first()

    # Propriété pour récupérer le contact prioritaire
    @property
    def contact_prioritaire(self):
        return self.contacts_urgence.filter(prioritaire=True).first()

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
        # Limite à 4 contacts maximum par client
        constraints = [
            models.UniqueConstraint(
                fields=['client', 'prioritaire'],
                condition=models.Q(prioritaire=True),
                name='unique_prioritaire_par_client'
            )
        ]

    def __str__(self):
        return f"{self.firstname} {self.lastname} ({self.lien_parente})"
    
    def save(self, *args, **kwargs):
        # S'assurer qu'il n'y a qu'un seul contact prioritaire
        if self.prioritaire:
            # Désactiver les autres contacts prioritaires pour ce client
            ContactUrgence.objects.filter(
                client=self.client, 
                prioritaire=True
            ).exclude(pk=self.pk).update(prioritaire=False)
        super().save(*args, **kwargs)


class Abonnement(models.Model):
    FORMULE_CHOICES = [
        ('base', 'Formule Base'),
        ('medicale', 'Formule Médicale'),
    ]
    STATUT_CHOICES = [
        ('actif', 'Actif'),
        ('inactif', 'Inactif'),
        ('suspendu', 'Suspendu'),
    ]
    
    client = models.ForeignKey(Client, on_delete=models.CASCADE, related_name='abonnements')
    formule = models.CharField(max_length=20, choices=FORMULE_CHOICES, default='base')
    date_debut = models.DateField()
    date_fin = models.DateField()
    statut = models.CharField(max_length=20, choices=STATUT_CHOICES, default='actif')
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        verbose_name = "Abonnement"
        verbose_name_plural = "Abonnements"
        ordering = ['-date_debut']
    
    def __str__(self):
        return f"{self.client} - {self.get_formule_display()}"
    
    @property
    def est_actif(self):
        from django.utils import timezone
        return (self.statut == 'actif' and 
                self.date_debut <= timezone.now().date() <= self.date_fin)