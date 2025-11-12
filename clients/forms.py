from django import forms
from django.db.models import Q
from django.core.exceptions import ValidationError
from .models import Client, ContactUrgence
from .country_data import COUNTRY_CHOICES, DIAL_CODE_CHOICES

class ClientForm(forms.ModelForm):
    phone_code = forms.ChoiceField(
        choices=[("", "Indicatif")] + DIAL_CODE_CHOICES,
        required=False,
        label="Indicatif téléphonique"
    )
    phone_number = forms.CharField(
        max_length=15,
        required=False,
        label="Numéro de téléphone"
    )
    
    # Champ personnalisé pour l'appareil
    appareil = forms.ModelChoiceField(
        queryset=None,
        required=False,
        label="Appareil à assigner",
        empty_label="Aucun appareil sélectionné",
        widget=forms.Select(attrs={'class': 'form-control'})
    )
    
    class Meta:
        model = Client
        fields = [
            'firstname', 'lastname', 'email', 'date_naissance', 'adresse',
            'ville', 'code_postal', 'pays', 'groupe_sanguin',
            'allergies', 'notes_medicales', 'consentement_sante'
        ]
        widgets = {
            'firstname': forms.TextInput(attrs={
                'class': 'form-control', 
                'required': 'required',
                'placeholder': 'Prénom'
            }),
            'lastname': forms.TextInput(attrs={
                'class': 'form-control', 
                'required': 'required',
                'placeholder': 'Nom'
            }),
            'email': forms.EmailInput(attrs={
                'class': 'form-control',
                'placeholder': 'email@exemple.com'
            }),
            'date_naissance': forms.DateInput(attrs={
                'type': 'date', 
                'class': 'form-control'
            }),
            'adresse': forms.Textarea(attrs={
                'rows': 3, 
                'class': 'form-control',
                'placeholder': 'Adresse complète'
            }),
            'ville': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Ville'
            }),
            'code_postal': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Code postal'
            }),
            'pays': forms.Select(attrs={'class': 'form-control'}),
            'groupe_sanguin': forms.Select(attrs={'class': 'form-control'}),
            'allergies': forms.Textarea(attrs={
                'rows': 3, 
                'class': 'form-control',
                'placeholder': 'Liste des allergies connues'
            }),
            'notes_medicales': forms.Textarea(attrs={
                'rows': 4, 
                'class': 'form-control',
                'placeholder': 'Informations médicales importantes'
            }),
            'consentement_sante': forms.CheckboxInput(attrs={
                'class': 'form-check-input'
            }),
        }
        labels = {
            'consentement_sante': 'Consentement au partage des données de santé en cas d\'urgence'
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)

        self.fields['pays'].choices = [("", "Sélectionner un pays")] + COUNTRY_CHOICES
        self.fields['groupe_sanguin'].choices = [("", "Inconnu")] + [
            (bt, bt) for bt in ["A+", "A-", "B+", "B-", "AB+", "AB-", "O+", "O-"]
        ]

        from devices.models import Device

        if self.instance and self.instance.pk:
            # En édition : appareils libres OU déjà assignés à ce client
            self.fields['appareil'].queryset = Device.objects.filter(
                Q(status="active") & (Q(assigned_to__isnull=True) | Q(assigned_to=self.instance))
            )
            if self.instance.devices.exists():
                self.fields['appareil'].initial = self.instance.devices.first()
            
            # PRÉ-REMPLIR LE TÉLÉPHONE EXISTANT
            if self.instance.telephone:
                # Essayer de détecter l'indicatif
                for code, name in DIAL_CODE_CHOICES:
                    if self.instance.telephone.startswith(code):
                        self.fields['phone_code'].initial = code
                        self.fields['phone_number'].initial = self.instance.telephone[len(code):]
                        break
                else:
                    # Si aucun indicatif trouvé, mettre tout dans le numéro
                    self.fields['phone_number'].initial = self.instance.telephone
        else:
            # En création : uniquement les appareils actifs et non assignés
            self.fields['appareil'].queryset = Device.objects.filter(
                status="active", assigned_to__isnull=True
            )

        self.fields['firstname'].required = True
        self.fields['lastname'].required = True

    def clean(self):
        cleaned_data = super().clean()
        phone_code = cleaned_data.get('phone_code', '')
        phone_number = cleaned_data.get('phone_number', '')
        email = cleaned_data.get('email', '')

        # Vérifier qu'au moins email ou téléphone est fourni
        if not email and not phone_number:
            raise ValidationError("Au moins un email ou un numéro de téléphone doit être fourni.")

        # Nettoyer le numéro de téléphone
        if phone_number:
            phone_number = ''.join(filter(str.isdigit, phone_number))
            cleaned_data['telephone'] = f"{phone_code}{phone_number}"
        else:
            cleaned_data['telephone'] = ''
            
        return cleaned_data

    def save(self, commit=True):
        instance = super().save(commit=False)
        instance.telephone = self.cleaned_data.get('telephone', '')
        
        if commit:
            instance.save()
            appareil = self.cleaned_data.get('appareil')
            
            # Libérer les anciens appareils
            instance.devices.update(assigned_to=None)
            
            # Assigner le nouvel appareil
            if appareil:
                appareil.assigned_to = instance
                appareil.save()
                instance.devices.add(appareil)
                
        return instance


class ContactUrgenceForm(forms.ModelForm):
    emergency_phone_code = forms.ChoiceField(
        choices=[("", "Indicatif")] + DIAL_CODE_CHOICES,
        required=False,
        label="Indicatif"
    )
    emergency_phone_number = forms.CharField(
        max_length=15,
        required=False,
        label="Numéro",
        widget=forms.TextInput(attrs={'placeholder': 'XX XX XX XX'})
    )

    class Meta:
        model = ContactUrgence
        fields = ['firstname', 'lastname', 'lien_parente', 'prioritaire']
        widgets = {
            'firstname': forms.TextInput(attrs={
                'class': 'form-control', 
                'placeholder': 'Prénom'
            }),
            'lastname': forms.TextInput(attrs={
                'class': 'form-control', 
                'placeholder': 'Nom'
            }),
            'lien_parente': forms.Select(attrs={'class': 'form-control'}),
            'prioritaire': forms.CheckboxInput(attrs={'class': 'form-check-input'}),
        }
        labels = {
            'prioritaire': 'Contact prioritaire'
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        
        # Configuration des choix de lien de parenté
        self.fields['lien_parente'].choices = [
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

        # PRÉ-REMPLIR LE TÉLÉPHONE EXISTANT POUR LES CONTACTS D'URGENCE
        if self.instance and self.instance.pk and self.instance.telephone:
            for code, name in DIAL_CODE_CHOICES:
                if self.instance.telephone.startswith(code):
                    self.fields['emergency_phone_code'].initial = code
                    self.fields['emergency_phone_number'].initial = self.instance.telephone[len(code):]
                    break
            else:
                self.fields['emergency_phone_number'].initial = self.instance.telephone

    def clean(self):
        cleaned_data = super().clean()
        phone_code = cleaned_data.get('emergency_phone_code', '')
        phone_number = cleaned_data.get('emergency_phone_number', '')

        # Nettoyer le numéro de téléphone
        if phone_number:
            phone_number = ''.join(filter(str.isdigit, phone_number))
            cleaned_data['telephone'] = f"{phone_code}{phone_number}"
        else:
            cleaned_data['telephone'] = ''
            
        return cleaned_data

    def save(self, commit=True):
        instance = super().save(commit=False)
        instance.telephone = self.cleaned_data.get('telephone', '')
        if commit:
            instance.save()
        return instance


# Formset pour les contacts d'urgence (maximum 4)
ContactUrgenceFormSet = forms.inlineformset_factory(
    Client,
    ContactUrgence,
    form=ContactUrgenceForm,
    extra=4,  # Maximum 4 contacts
    can_delete=True,  # Permettre la suppression
    max_num=4,  # Maximum 4 contacts
    min_num=1,  # Minimum 1 contact
    validate_min=True,
    fields=['firstname', 'lastname', 'lien_parente', 'telephone', 'prioritaire']
)