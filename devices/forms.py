# devices/forms.py
from django import forms
from .models import Device

class DeviceForm(forms.ModelForm):
    class Meta:
        model = Device
        fields = ['name', 'device_id', 'device_type', 'status', 'assigned_to', 
                 'purchase_date', 'last_maintenance', 'notes']
        widgets = {
            'purchase_date': forms.DateInput(attrs={'type': 'date'}),
            'last_maintenance': forms.DateInput(attrs={'type': 'date'}),
            'notes': forms.Textarea(attrs={'rows': 4}),
        }
    def clean_serial(self):
        serial = self.cleaned_data.get('serial')
        if Device.objects.exclude(pk=self.instance.pk).filter(serial=serial).exists():
            raise forms.ValidationError("Ce numéro de série est déjà utilisé par un autre appareil.")
        return serial