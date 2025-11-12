# forms.py
from django import forms
from django.contrib.auth.models import User, Group
from django.core.exceptions import ValidationError
import re

class UserForm(forms.ModelForm):
    ROLE_CHOICES = [
        ('', 'Sélectionner un rôle'),
        ('admin', 'Administrateur'),
        ('operator', 'Opérateur'),
        ('viewer', 'Observateur'),
    ]
    
    role = forms.ChoiceField(choices=ROLE_CHOICES, required=True)
    password = forms.CharField(
        widget=forms.PasswordInput,
        min_length=8,
        required=True,
        help_text="Minimum 8 caractères"
    )
    confirm_password = forms.CharField(
        widget=forms.PasswordInput,
        required=True,
        help_text="Confirmez le mot de passe"
    )
    
    class Meta:
        model = User
        fields = ['first_name', 'last_name', 'email', 'username', 'is_active']
        labels = {
            'first_name': 'Prénom *',
            'last_name': 'Nom *',
            'email': 'Email *',
            'username': 'Nom d\'utilisateur *',
            'is_active': 'Utilisateur actif',
        }
        help_texts = {
            'username': '3-50 caractères: lettres, chiffres, _, -, . uniquement',
            'first_name': '2-50 caractères',
            'last_name': '2-50 caractères',
            'email': 'Adresse email valide',
        }
        widgets = {
            'first_name': forms.TextInput(attrs={'maxlength': '50'}),
            'last_name': forms.TextInput(attrs={'maxlength': '50'}),
            'username': forms.TextInput(attrs={'maxlength': '50', 'pattern': '[a-zA-Z0-9_\\-\\.]{3,50}'}),
        }
    
    def clean_username(self):
        username = self.cleaned_data.get('username')
        if not re.match(r'^[a-zA-Z0-9_\-\.]{3,50}$', username):
            raise ValidationError("Le nom d'utilisateur doit contenir entre 3 et 50 caractères alphanumériques, underscores, tirets ou points.")
        return username
    
    def clean(self):
        cleaned_data = super().clean()
        password = cleaned_data.get('password')
        confirm_password = cleaned_data.get('confirm_password')
        
        if password and confirm_password and password != confirm_password:
            self.add_error('confirm_password', "Les mots de passe ne correspondent pas.")
        
        return cleaned_data
    
    def save(self, commit=True):
        user = super().save(commit=False)
        user.set_password(self.cleaned_data['password'])
        
        if commit:
            user.save()
            
            # Attribution du rôle
            role = self.cleaned_data['role']
            if role == 'admin':
                user.is_superuser = True
                user.is_staff = True
            elif role == 'operator':
                group, created = Group.objects.get_or_create(name='Operators')
                user.groups.add(group)
            elif role == 'viewer':
                group, created = Group.objects.get_or_create(name='Viewers')
                user.groups.add(group)
            
            user.save()
        
        return user