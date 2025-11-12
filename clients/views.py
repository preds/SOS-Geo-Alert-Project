# clients/views.py
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required, user_passes_test
from django.contrib import messages
from django.http import JsonResponse, HttpResponseForbidden

from .country_data import COUNTRIES, COUNTRY_CHOICES, DIAL_CODE_CHOICES
from .models import Client, ContactUrgence
from .forms import ClientForm, ContactUrgenceFormSet
from devices.models import Device
from django.views.generic import View

from django.contrib.auth.decorators import login_required
from django.db.models import Q
from devices.models import Device
import csv
from django.http import HttpResponse

from core.export_utils import ExportManager, ClientExporter


def is_administrateur(user):
    return user.is_staff or user.is_superuser
# clients/views.py
# clients/views.py
@login_required
def clients_view(request):
    is_administrateur = request.user.is_staff or request.user.is_superuser
    clients = Client.objects.all().prefetch_related('devices')  # Utiliser prefetch_related pour les relations many-to-many
    
    # Calcul des statistiques - CORRIGÉ
    clients_with_devices = clients.filter(devices__isnull=False).distinct().count()
    
    # Pour les autres statistiques, on va les adapter
    # Si vous n'avez pas de champ status, on considère tous les clients comme actifs
    active_clients = clients.count()  # Tous les clients sont considérés actifs
    
    clients_with_emergency_contacts = clients.filter(
        contacts_urgence__isnull=False
    ).distinct().count()
    
    context = {
        'active_page': 'clients',
        'page_title': 'Clients',
        'clients': clients,
        'is_administrateur': is_administrateur,
        'clients_with_devices': clients_with_devices,
        'active_clients': active_clients,
        'clients_with_emergency_contacts': clients_with_emergency_contacts,
        'COUNTRY_CHOICES': COUNTRY_CHOICES
    }
    
    return render(request, 'pages/gestion_des_donnees/clients/clients.html', context)

# clients/views.py
@login_required
@user_passes_test(is_administrateur)
def add_client(request):
    if request.method == 'POST':
        form = ClientForm(request.POST)
        contact_formset = ContactUrgenceFormSet(request.POST, prefix='contacts')
        
        if form.is_valid() and contact_formset.is_valid():
            try:
                # Sauvegarder le client
                client = form.save(commit=False)
                client.save()
                
                # Sauvegarder les contacts d'urgence
                contacts = contact_formset.save(commit=False)
                
                # Vérifier qu'au moins un contact a un numéro de téléphone
                contacts_avec_telephone = [c for c in contacts if c.telephone]
                if not contacts_avec_telephone:
                    messages.error(request, "Au moins un contact d'urgence doit avoir un numéro de téléphone.")
                    return render(request, 'pages/gestion_des_donnees/clients/add_client.html', {
                        'active_page': 'clients',
                        'page_title': 'Ajouter un client',
                        'form': form,
                        'contact_formset': contact_formset,
                        'is_administrateur': True,
                        'COUNTRY_CHOICES': COUNTRY_CHOICES,
                        'DIAL_CODE_CHOICES': DIAL_CODE_CHOICES
                    })
                
                # S'assurer qu'il y a exactement un contact prioritaire
                contacts_prioritaires = [c for c in contacts if c.prioritaire]
                if len(contacts_prioritaires) != 1:
                    # Si aucun ou plusieurs prioritaires, définir le premier comme prioritaire
                    if contacts:
                        contacts[0].prioritaire = True
                        if len(contacts_prioritaires) > 1:
                            # Désactiver les autres prioritaires
                            for i, contact in enumerate(contacts):
                                if i > 0:
                                    contact.prioritaire = False
                
                # Sauvegarder tous les contacts
                for contact in contacts:
                    contact.client = client
                    contact.save()
                
                # Sauvegarder les contacts supprimés
                for contact in contact_formset.deleted_objects:
                    contact.delete()
                
                messages.success(request, f"Le client {client.firstname} {client.lastname} a été créé avec succès!")
                return redirect('clients:clients')
                
            except Exception as e:
                messages.error(request, f"Erreur lors de la création du client: {str(e)}")
        else:
            # Afficher les erreurs détaillées
            for field, errors in form.errors.items():
                for error in errors:
                    messages.error(request, f"{field}: {error}")
            
            for i, formset_form in enumerate(contact_formset):
                for field, errors in formset_form.errors.items():
                    for error in errors:
                        messages.error(request, f"Contact {i+1} - {field}: {error}")
    else:
        form = ClientForm()
        contact_formset = ContactUrgenceFormSet(prefix='contacts')
    
    context = {
        'active_page': 'clients',
        'page_title': 'Ajouter un client',
        'form': form,
        'contact_formset': contact_formset,
        'is_administrateur': True,
        'COUNTRY_CHOICES': COUNTRY_CHOICES,
        'DIAL_CODE_CHOICES': DIAL_CODE_CHOICES
    }
    return render(request, 'pages/gestion_des_donnees/clients/add_client.html', context)

# clients/views.py
@login_required
@user_passes_test(is_administrateur)
def edit_client(request, client_id):
    client = get_object_or_404(Client, id=client_id)
    
    # Récupérer le premier appareil assigné (s'il y en a un)
    anciens_appareils = client.devices.all()
    ancien_appareil = anciens_appareils.first() if anciens_appareils.exists() else None
    
    if request.method == 'POST':
        form = ClientForm(request.POST, instance=client)
        contact_formset = ContactUrgenceFormSet(request.POST, instance=client, prefix='contacts')
        
        if form.is_valid() and contact_formset.is_valid():
            try:
                # Sauvegarder le client
                client = form.save(commit=False)
                client.save()
                
                # Gérer la mise à jour des appareils (relation many-to-many)
                nouvel_appareil = form.cleaned_data.get('appareil')
                
                # Si l'appareil a changé
                if ancien_appareil != nouvel_appareil:
                    # Libérer les anciens appareils
                    client.devices.clear()
                    
                    # Assigner le nouvel appareil
                    if nouvel_appareil:
                        # Vérifier que le nouvel appareil n'est pas déjà assigné
                        if nouvel_appareil.assigned_to is None or nouvel_appareil.assigned_to == client:
                            nouvel_appareil.assigned_to = client
                            nouvel_appareil.save()
                            client.devices.add(nouvel_appareil)
                        else:
                            messages.error(request, f"L'appareil {nouvel_appareil.name} est déjà assigné à un autre client.")
                            return render(request, 'pages/gestion_des_donnees/clients/edit_client.html', {
                                'active_page': 'clients',
                                'page_title': 'Modifier le client',
                                'form': form,
                                'contact_formset': contact_formset,
                                'client': client,
                                'is_administrateur': True,
                                'COUNTRY_CHOICES': COUNTRY_CHOICES,
                                'DIAL_CODE_CHOICES': DIAL_CODE_CHOICES
                            })
                
                # Sauvegarder les contacts d'urgence
                contact_formset.save()
                
                messages.success(request, f"Le client {client.firstname} {client.lastname} a été modifié avec succès!")
                return redirect('clients:clients')
                
            except Exception as e:
                messages.error(request, f"Erreur lors de la modification du client: {str(e)}")
    else:
        form = ClientForm(instance=client)
        # Pré-remplir l'appareil s'il y en a un
        if ancien_appareil:
            form.fields['appareil'].initial = ancien_appareil
        
        contact_formset = ContactUrgenceFormSet(instance=client, prefix='contacts')
    
    context = {
        'active_page': 'clients',
        'page_title': 'Modifier le client',
        'form': form,
        'contact_formset': contact_formset,
        'client': client,
        'is_administrateur': True,
        'COUNTRY_CHOICES': COUNTRY_CHOICES,
        'DIAL_CODE_CHOICES': DIAL_CODE_CHOICES
    }
    return render(request, 'pages/gestion_des_donnees/clients/edit_client.html', context)

# clients/views.py - Correction de delete_client
# clients/views.py - Correction de delete_client
@login_required
@user_passes_test(is_administrateur)
def delete_client(request, client_id):
    client = get_object_or_404(Client, id=client_id)
    
    if request.method == 'POST':
        try:
            # Libérer les appareils assignés
            if client.devices.exists():
                for device in client.devices.all():
                    device.assigned_to = None
                    device.save()
                client.devices.clear()  # Vider la relation many-to-many
            
            client_name = f"{client.firstname} {client.lastname}"
            client.delete()
            messages.success(request, f"Le client {client_name} a été supprimé avec succès!")
            return redirect('clients:clients')
        except Exception as e:
            messages.error(request, f"Erreur lors de la suppression du client: {str(e)}")
            return redirect('clients:clients')
    
    context = {
        'active_page': 'clients',
        'page_title': 'Supprimer le client',
        'client': client,
        'is_administrateur': True
    }
    return render(request, 'pages/gestion_des_donnees/clients/delete_client.html', context)

# clients/views.py - Correction de client_detail
@login_required
def client_detail(request, client_id):
    client = get_object_or_404(
        Client.objects.prefetch_related('devices', 'contacts_urgence'), 
        id=client_id
    )
    
    # Vérifier les permissions de manière plus sécurisée
    if not is_administrateur(request.user):
        return HttpResponseForbidden("Vous n'avez pas accès à ce client")
    
    contacts_urgence = client.contacts_urgence.all()
    
    context = {
        'active_page': 'clients',
        'page_title': f'Détails - {client.firstname} {client.lastname}',
        'client': client,
        'contacts_urgence': contacts_urgence,
        'is_administrateur': True
    }
    return render(request, 'pages/gestion_des_donnees/clients/client_detail.html', context)

@login_required
def get_available_devices(request):
    """API endpoint pour rechercher des appareils disponibles"""
    search_term = request.GET.get('search', '').strip()
    
    # Filtrer les appareils actifs non assignés
    appareils = Device.objects.filter(status="active", assigned_to__isnull=True)

    
    if search_term:
        appareils = appareils.filter(
            Q(name__icontains=search_term) |
            Q(model__icontains=search_term) |
            Q(serial_number__icontains=search_term) |
            Q(device_id__icontains=search_term)
        )[:10]
    
    results = [{
        'id': appareil.id,
        'text': f"{appareil.name} ({appareil.device_id}) - {appareil.model}",
        'name': appareil.name,
        'model': appareil.model,
        'serial': getattr(appareil, 'serial_number', ''),
        'device_id': appareil.device_id
    } for appareil in appareils]
    
    return JsonResponse(results, safe=False)




@login_required
@user_passes_test(is_administrateur)
def export_clients_csv(request):
    """Export des clients en CSV"""
    try:
        headers, data = ClientExporter.get_export_data('csv')
        response = ExportManager.export_csv(headers, data, 'clients_export')
        messages.success(request, "Export CSV réussi !")
        return response
    except Exception as e:
        messages.error(request, f"Erreur lors de l'export CSV: {str(e)}")
        return redirect('clients:clients')