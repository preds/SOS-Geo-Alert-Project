# devices/views.py

from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required,user_passes_test
from django.contrib import messages
from django.http import HttpResponse
from django.db import IntegrityError
from django.utils import timezone
from datetime import timedelta


import csv
from .models import Device
from .forms import DeviceForm
from core.export_utils import ExportManager, DeviceExporter

def is_administrateur(user):
    return user.is_staff and user.is_superuser

@login_required
@user_passes_test(is_administrateur)
def devices_view(request):
    # Ne pas trier par défaut, laisser le JavaScript gérer le tri
    devices = Device.objects.all()
    
    # Calcul des statistiques manquantes
    active_devices = Device.objects.filter(status='active').count()
    assigned_devices = Device.objects.filter(assigned_to__isnull=False).count()
    maintenance_devices = Device.objects.filter(status='maintenance').count()
    
    context = {
        'active_page': 'devices',
        'page_title': 'Appareils',
        'devices': devices,
        'active_devices': active_devices,
        'assigned_devices': assigned_devices,
        'maintenance_devices': maintenance_devices,
    }
    return render(request, 'pages/gestion_des_donnees/devices/devices.html', context)

@login_required
def add_device(request):
    if request.method == 'POST':
        form = DeviceForm(request.POST)
        if form.is_valid():
            try:
                device = form.save()
                messages.success(request, f"L'appareil {device.name} a été créé avec succès!")
                return redirect('devices:devices')
            except IntegrityError:
                messages.error(request, "Un appareil avec cet ID existe déjà.")
        else:
            # Afficher les erreurs du formulaire
            for field, errors in form.errors.items():
                for error in errors:
                    messages.error(request, f"Erreur {field}: {error}")
    else:
        form = DeviceForm()
    
    context = {
        'active_page': 'devices',
        'page_title': 'Ajouter un appareil',
        'form': form,
    }
    return render(request, 'pages/gestion_des_donnees/devices/add_device.html', context)



@login_required
def edit_device(request, device_id):
    device = get_object_or_404(Device, id=device_id)
    
    if request.method == 'POST':
        form = DeviceForm(request.POST, instance=device)
        if form.is_valid():
            try:
                device = form.save()
                messages.success(request, f"L'appareil {device.name} a été modifié avec succès!")
                return redirect('devices:devices')
            except IntegrityError:
                # Vérifie que ton formulaire a bien un champ 'serial'
                form.add_error('serial', "Ce numéro de série est déjà utilisé par un autre appareil.")
    else:
        form = DeviceForm(instance=device)
    
    context = {
        'active_page': 'devices',
        'page_title': 'Modifier un appareil',
        'form': form,
        'device': device,
    }
    return render(request, 'pages/gestion_des_donnees/devices/edit_device.html', context)

@login_required
def delete_device(request, device_id):
    device = get_object_or_404(Device, id=device_id)
    
    if request.method == 'POST':
        device_name = device.name
        device.delete()
        messages.success(request, f"L'appareil {device_name} a été supprimé avec succès!")
        return redirect('devices:devices')
    
    context = {
        'active_page': 'devices',
        'page_title': 'Supprimer un appareil',
        'device': device,
    }
    return render(request, 'pages/gestion_des_donnees/devices/delete_device.html', context)

@login_required
def export_devices(request):
    """Exporte tous les appareils"""
    format_type = request.GET.get('format', 'csv')
    
    try:
        if format_type == 'csv':
            headers, data = DeviceExporter.get_export_data('csv')
            response = ExportManager.export_csv(headers, data, 'devices_export')
        elif format_type == 'excel':
            headers, data = DeviceExporter.get_export_data('excel')
            response = ExportManager.export_excel(headers, data, 'devices_export')
        elif format_type == 'pdf':
            headers, data = DeviceExporter.get_export_data('pdf')
            response = ExportManager.export_pdf(headers, data, 'devices_export', 'Export Appareils')
        else:
            messages.error(request, "Format d'export non supporté")
            return redirect('devices:devices')
        
        messages.success(request, f"Export {format_type.upper()} réussi !")
        return response
        
    except Exception as e:
        messages.error(request, f"Erreur lors de l'export: {str(e)}")
        return redirect('devices:devices')

@login_required
def device_detail(request, device_id):
    device = get_object_or_404(Device, id=device_id)
    
    context = {
        'active_page': 'devices',
        'page_title': f'Détails - {device.name}',
        'device': device,
    }
    return render(request, 'pages/gestion_des_donnees/devices/device_detail.html', context)



@login_required
def device_heartbeats(request, device_id=None):
    """
    Vue pour afficher les heartbeats des devices
    """
    # Récupérer tous les devices ou un device spécifique
    if device_id:
        device = get_object_or_404(Device, id=device_id)
        devices = [device]
        single_device_view = True
    else:
        devices = Device.objects.all().order_by('-last_connection')
        single_device_view = False
    
    # Statistiques des heartbeats
    now = timezone.now()
    one_hour_ago = now - timedelta(hours=1)
    one_day_ago = now - timedelta(days=1)
    one_week_ago = now - timedelta(weeks=1)
    
    # Calculer les statistiques
    total_devices = devices.count() if not single_device_view else 1
    online_devices = devices.filter(
        last_connection__gte=one_hour_ago,
        connection_status='online'
    ).count() if not single_device_view else (1 if device.last_connection and device.last_connection >= one_hour_ago else 0)
    
    offline_devices = total_devices - online_devices
    
    # Préparer les données pour le template
    device_data = []
    for dev in devices:
        device_data.append({
            'id': dev.id,
            'name': dev.name,
            'device_id': dev.device_id,
            'device_type': dev.device_type,
            'status': dev.status,
            'connection_status': dev.connection_status,
            'last_connection': dev.last_connection,
            'battery_level': dev.battery_level,
            'last_known_location': dev.last_known_location,
            'is_online': dev.is_online,
            'battery_status': dev.battery_status,
            'time_since_last_heartbeat': now - dev.last_connection if dev.last_connection else None,
            'assigned_to': dev.assigned_to,
        })
    
    context = {
        'devices': device_data,
        'single_device_view': single_device_view,
        'selected_device': device if device_id else None,
        'stats': {
            'total': total_devices,
            'online': online_devices,
            'offline': offline_devices,
            'online_percentage': (online_devices / total_devices * 100) if total_devices > 0 else 0,
        },
        'time_ranges': {
            'one_hour_ago': one_hour_ago,
            'one_day_ago': one_day_ago,
            'one_week_ago': one_week_ago,
        }
    }
    
    return render(request, 'pages/gestion_des_donnees/devices/device_heartbeats.html', context)