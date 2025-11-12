from django import forms
from .models import Client, ContactUrgence
from .country_data import COUNTRY_CHOICES, DIAL_CODE_CHOICES
from devices.models import Device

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
    
    class Meta:
        model = Client
        fields = ['firstname', 'lastname', 'email', 'date_naissance', 'adresse', 
                  'ville', 'code_postal', 'pays', 'groupe_sanguin', 
                  'allergies', 'notes_medicales', 'consentement_sante', 'appareil']
        
        widgets = {
            'firstname': forms.TextInput(attrs={'class': 'form-control', 'required': 'required'}),
            'lastname': forms.TextInput(attrs={'class': 'form-control', 'required': 'required'}),
            'email': forms.EmailInput(attrs={'class': 'form-control'}),
            'date_naissance': forms.DateInput(attrs={'type': 'date', 'class': 'form-control'}),
            'adresse': forms.Textarea(attrs={'rows': 3, 'class': 'form-control'}),
            'ville': forms.TextInput(attrs={'class': 'form-control'}),
            'code_postal': forms.TextInput(attrs={'class': 'form-control'}),
            'pays': forms.Select(attrs={'class': 'form-control'}),
            'groupe_sanguin': forms.Select(attrs={'class': 'form-control'}),
            'allergies': forms.Textarea(attrs={'rows': 3, 'class': 'form-control'}),
            'notes_medicales': forms.Textarea(attrs={'rows': 4, 'class': 'form-control'}),
            'consentement_sante': forms.CheckboxInput(attrs={'class': 'form-check-input'}),
            'appareil': forms.Select(attrs={'class': 'form-control'}),
        }
        
        labels = {
            'firstname': 'Prénom *',
            'lastname': 'Nom *',
            'email': 'Adresse email',
            'date_naissance': 'Date de naissance',
            'adresse': 'Adresse',
            'ville': 'Ville',
            'code_postal': 'Code postal',
            'pays': 'Pays',
            'groupe_sanguin': 'Groupe sanguin',
            'allergies': 'Allergies connues',
            'notes_medicales': 'Notes médicales importantes',
            'consentement_sante': 'Consentement santé',
            'appareil': 'Appareil attribué',
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['pays'].choices = [("", "Sélectionner un pays")] + COUNTRY_CHOICES
        self.fields['groupe_sanguin'].choices = [("", "Inconnu")] + [
            (bt, bt) for bt in ["A+", "A-", "B+", "B-", "AB+", "AB-", "O+", "O-"]
        ]
        
        # Filtrer les appareils actifs seulement
        self.fields['appareil'].queryset = Device.objects.filter(assigned_to=None)
        self.fields['appareil'].empty_label = "Aucun appareil sélectionné"
        
        self.fields['firstname'].required = True
        self.fields['lastname'].required = True

    def clean(self):
        cleaned_data = super().clean()
        phone_code = cleaned_data.get('phone_code', '')
        phone_number = cleaned_data.get('phone_number', '')
        cleaned_data['telephone'] = phone_code + phone_number if phone_number else ''
        return cleaned_data


class ContactUrgenceForm(forms.ModelForm):
    emergency_phone_code = forms.ChoiceField(
        choices=[("", "Indicatif")] + DIAL_CODE_CHOICES, 
        required=False, 
        label="Indicatif"
    )
    emergency_phone_number = forms.CharField(
        max_length=15, 
        required=False, 
        label="Numéro"
    )
    
    class Meta:
        model = ContactUrgence
        fields = ['firstname', 'lastname', 'lien_parente', 'prioritaire']
        
        widgets = {
            'firstname': forms.TextInput(attrs={'class': 'form-control'}),
            'lastname': forms.TextInput(attrs={'class': 'form-control'}),
            'lien_parente': forms.Select(attrs={'class': 'form-control'}),
            'prioritaire': forms.CheckboxInput(attrs={'class': 'form-check-input'}),
        }
        
        labels = {
            'firstname': 'Prénom',
            'lastname': 'Nom',
            'lien_parente': 'Lien de parenté',
            'prioritaire': 'Contact prioritaire',
        }

    def clean(self):
        cleaned_data = super().clean()
        phone_code = cleaned_data.get('emergency_phone_code', '')
        phone_number = cleaned_data.get('emergency_phone_number', '')
        cleaned_data['telephone'] = phone_code + phone_number if phone_number else ''
        return cleaned_data


ContactUrgenceFormSet = forms.inlineformset_factory(
    Client,
    ContactUrgence,
    form=ContactUrgenceForm,
    extra=2,
    can_delete=True,
    max_num=2,
    widgets={
        'firstname': forms.TextInput(attrs={'class': 'form-control'}),
        'lastname': forms.TextInput(attrs={'class': 'form-control'}),
        'lien_parente': forms.Select(attrs={'class': 'form-control'}),
        'telephone': forms.TextInput(attrs={'class': 'form-control'}),
        'prioritaire': forms.CheckboxInput(attrs={'class': 'form-check-input'}),
    }
)
