from datetime import timedelta
from django.shortcuts import render, get_object_or_404, redirect
from django.contrib.auth.decorators import login_required, user_passes_test
from django.contrib import messages
from django.http import JsonResponse
from django.db.models import Q, Count
from django.utils import timezone
import json
from .models import Alert, AlertResponse, CommunicationLog
from clients.models import Client
from devices.models import Device
from django.core.paginator import Paginator, EmptyPage, PageNotAnInteger
from django.conf import settings
from django.views.decorators.csrf import csrf_exempt
import logging

logger = logging.getLogger(__name__)



def is_operator(user):
    return user.groups.filter(name='Operators').exists() or user.is_staff
@login_required
def alerts_view(request):
    """Tableau de bord des alertes avec pagination"""
    if not is_operator(request.user):
        return render(request, 'errors/403.html', status=403)
    
    # Récupérer les paramètres
    tab = request.GET.get('tab', 'all')
    page_number = request.GET.get('page', 1)
    page_size = request.GET.get('page_size', 5)  # Changé à 10 par défaut
    
    # QuerySet de base
    alerts = Alert.objects.select_related('client', 'device', 'operator').all()
    
    # Appliquer les filtres selon l'onglet
    if tab == 'pending':
        alerts = alerts.filter(status='pending')
    elif tab == 'active':
        alerts = alerts.filter(status='in_progress')
    elif tab == 'resolved':
        alerts = alerts.filter(status='resolved')
    elif tab == 'cancelled':
        alerts = alerts.filter(status='cancelled')
    elif tab == 'medical':
        alerts = alerts.filter(alert_type='medical')
    
    # Appliquer les autres filtres
    status_filter = request.GET.get('status', '')
    type_filter = request.GET.get('type', '')
    date_filter = request.GET.get('date', '')
    search_query = request.GET.get('search', '')
    
    if status_filter:
        alerts = alerts.filter(status=status_filter)
    if type_filter:
        alerts = alerts.filter(alert_type=type_filter)
    if date_filter:
        today = timezone.now().date()
        if date_filter == 'today':
            alerts = alerts.filter(created_at__date=today)
        elif date_filter == 'yesterday':
            yesterday = today - timedelta(days=1)
            alerts = alerts.filter(created_at__date=yesterday)
        elif date_filter == 'week':
            week_ago = today - timedelta(days=7)
            alerts = alerts.filter(created_at__date__gte=week_ago)
        elif date_filter == 'month':
            month_ago = today - timedelta(days=30)
            alerts = alerts.filter(created_at__date__gte=month_ago)
    
    if search_query:
        alerts = alerts.filter(
            Q(client__firstname__icontains=search_query) |
            Q(client__lastname__icontains=search_query) |
            Q(client__id__icontains=search_query) |
            Q(device__name__icontains=search_query) |
            Q(device__device_id__icontains=search_query) |
            Q(operator__username__icontains=search_query)
        )
    
    # Tri
    sort = request.GET.get('sort', '')
    if sort:
        if sort.lstrip('-') in ['id', 'created_at']:
            alerts = alerts.order_by(sort)
        else:
            # Tri par défaut si le paramètre sort est invalide
            alerts = alerts.order_by('-created_at')
    else:
        # Tri par défaut : statut + date récente
        from django.db.models import Case, When, Value, IntegerField
        alerts = alerts.annotate(
            priority=Case(
                When(status='in_progress', then=Value(1)),
                When(status='pending', then=Value(2)),
                When(status='resolved', then=Value(3)),
                When(status='cancelled', then=Value(4)),
                default=Value(5),
                output_field=IntegerField(),
            )
        ).order_by('priority', '-created_at')
    
    # Pagination
    try:
        page_size = int(page_size)
    except (TypeError, ValueError):
        page_size = 10
    
    paginator = Paginator(alerts, page_size)
    
    try:
        alerts_page = paginator.page(page_number)
    except PageNotAnInteger:
        alerts_page = paginator.page(1)
    except EmptyPage:
        alerts_page = paginator.page(paginator.num_pages)
    
    # Statistiques pour tous les onglets
    stats = {
        'total': Alert.objects.count(),
        'pending': Alert.objects.filter(status='pending').count(),
        'in_progress': Alert.objects.filter(status='in_progress').count(),
        'resolved': Alert.objects.filter(status='resolved').count(),
        'cancelled': Alert.objects.filter(status='cancelled').count(),
        'medical': Alert.objects.filter(alert_type='medical').count(),
    }
    
    context = {
        'alerts': alerts_page,
        'stats': stats,
        'status_filter': status_filter,
        'type_filter': type_filter,
        'date_filter': date_filter,
        'search_query': search_query,
        'current_tab': tab,
        'page_title': 'Tableau de bord des alertes',
        'is_administrateur': request.user.is_staff,
    }
    
    return render(request, 'pages/alertes_incidents/alerts_dashboard.html', context)

# alerts/views.py
def create_response(request, alert_id):
    alert = get_object_or_404(Alert, id=alert_id)
    if request.method == 'POST':
        # Traiter la création de la réponse
        response_type = request.POST.get('response_type')
        message = request.POST.get('message')
        # ... votre logique de création de réponse
        
        messages.success(request, "Réponse créée avec succès")
        return redirect('alerts:alert_detail', alert_id=alert_id)
    
@login_required
def get_tab_content(request, tab_name):
    """Endpoint pour récupérer le contenu des onglets via AJAX"""
    if not is_operator(request.user):
        return JsonResponse({'error': 'Non autorisé'}, status=403)
    
    # Filtrer les alertes selon l'onglet
    alerts = Alert.objects.select_related('client', 'device', 'operator')
    
    if tab_name == 'pending':
        alerts = alerts.filter(status='pending').order_by('-created_at')
    elif tab_name == 'active':
        alerts = alerts.filter(status='in_progress').order_by('-created_at')
    elif tab_name == 'medical':
        alerts = alerts.filter(alert_type='medical').order_by('-created_at')
    else:
        alerts = alerts.order_by('-created_at')
    
    # Préparer les données pour la réponse JSON
    alerts_data = []
    for alert in alerts:
        alerts_data.append({
            'id': alert.id,
            'client_name': f"{alert.client.firstname} {alert.client.lastname}",
            'client_id': alert.client.id,
            'type': alert.get_alert_type_display(),
            'status': alert.get_status_display(),
            'device_name': alert.device.name if alert.device else 'N/A',
            'operator_name': alert.operator.get_full_name() if alert.operator else 'Non assigné',
            'created_at': alert.created_at.strftime('%d/%m/%Y %H:%M'),
            'is_urgent': alert.alert_type == 'medical' and alert.status == 'pending'
        })
    
    return JsonResponse({
        'alerts': alerts_data,
        'count': alerts.count()
    })
@login_required
def alert_history_view(request):
    """Historique des alertes"""
    if not is_operator(request.user):
        return render(request, 'errors/403.html', status=403)
    
    alerts = Alert.objects.select_related('client', 'device', 'operator').all().order_by('-created_at')
    
    context = {
        'alerts': alerts,
        'page_title': 'Historique des alertes'
    }
    return render(request, 'pages/alertes_incidents/alert_history.html', context)

@login_required
def alert_detail(request, alert_id):
    """Détail d'une alerte"""
    if not is_operator(request.user):
        return render(request, 'errors/403.html', status=403)
    
    alert = get_object_or_404(
        Alert.objects.select_related('client', 'device', 'operator')
        .prefetch_related('responses', 'communications'),
        id=alert_id
    )
    
    # Si l'alerte est en statut "pending" et qu'on accède à la page détail, la prendre en charge automatiquement
    if alert.status == 'pending' and not alert.operator:
        alert.operator = request.user
        alert.status = 'in_progress'
        alert.acknowledged_at = timezone.now()
        alert.save()
        
        # Créer un log de réponse
        AlertResponse.objects.create(
            alert=alert,
            operator=request.user,
            response_type='info',
            message=f"L'alerte a été prise en charge automatiquement par {request.user.get_full_name()} lors de l'accès aux détails"
        )
    
    if request.method == 'POST':
        action = request.POST.get('action')
        
        if action == 'take_charge' and alert.status == 'pending':
            # Prendre en charge une alerte en attente
            alert.operator = request.user
            alert.status = 'in_progress'
            alert.acknowledged_at = timezone.now()
            alert.save()
            
            # Créer un log de réponse
            AlertResponse.objects.create(
                alert=alert,
                operator=request.user,
                response_type='info',
                message=f"L'alerte a été prise en charge par {request.user.get_full_name()}"
            )
            
            messages.success(request, "Vous avez pris en charge cette alerte.")
            return redirect('alerts:alert_detail', alert_id=alert.id)
        
        elif action == 'resolve' and alert.status == 'in_progress':
            # Vérifier que seul l'opérateur qui a pris en charge peut résoudre
            if alert.operator == request.user:
                alert.status = 'resolved'
                alert.resolved_at = timezone.now()
                alert.save()
                
                # Créer un log de résolution
                AlertResponse.objects.create(
                    alert=alert,
                    operator=request.user,
                    response_type='info',
                    message="L'alerte a été marquée comme résolue"
                )
                
                messages.success(request, "Alerte marquée comme résolue.")
            else:
                messages.error(request, "Seul l'opérateur ayant pris en charge cette alerte peut la résoudre.")
            
            return redirect('alerts:alert_detail', alert_id=alert.id)
    
    context = {
        'alert': alert,
        'page_title': f'Alerte #{alert.id}'
    }
    return render(request, 'pages/alertes_incidents/alert_detail.html', context)

@login_required
def create_alert_response(request, alert_id):
    """Créer une réponse à une alerte"""
    if not is_operator(request.user):
        return JsonResponse({'error': 'Non autorisé'}, status=403)
    
    alert = get_object_or_404(Alert, id=alert_id)
    
    if request.method == 'POST':
        response_type = request.POST.get('response_type')
        service_type = request.POST.get('service_type', '')
        message = request.POST.get('message', '')
        
        # Si l'opérateur prend en charge l'alerte
        if not alert.operator:
            alert.operator = request.user
            alert.status = 'in_progress'
            alert.acknowledged_at = timezone.now()
            alert.save()
        
        response = AlertResponse.objects.create(
            alert=alert,
            operator=request.user,
            response_type=response_type,
            service_type=service_type,
            message=message
        )
        
        # Créer un log de communication
        CommunicationLog.objects.create(
            alert=alert,
            operator=request.user,
            communication_type='call' if response_type == 'call' else 'app_message',
            message=message,
            is_outgoing=True
        )
        
        # Si c'est un envoi de secours, créer une intervention
        if response_type == 'dispatch':
            try:
                from operations.models import Intervention
                Intervention.objects.create(
                    alert=alert,
                    service_type=service_type,
                    status='dispatched',
                    assigned_to=request.user
                )
                messages.success(request, f"Secours ({service_type}) envoyés avec succès")
            except ImportError:
                messages.success(request, "Demande de secours enregistrée")
        
        return JsonResponse({'success': True, 'response_id': response.id})
    
    return JsonResponse({'error': 'Méthode non autorisée'}, status=405)

# API pour l'application mobile
def mobile_create_alert(request):
    """Endpoint pour créer une alerte depuis l'app mobile"""
    if request.method == 'POST':
        try:
            device_id = request.POST.get('device_id')
            client_id = request.POST.get('client_id')
            alert_type = request.POST.get('alert_type', 'medical')
            
            device = Device.objects.get(device_id=device_id)
            client = Client.objects.get(id=client_id)
            
            alert = Alert.objects.create(
                client=client,
                device=device,
                alert_type=alert_type,
                latitude=request.POST.get('latitude'),
                longitude=request.POST.get('longitude'),
                location_address=request.POST.get('location_address', '')
            )
            
            return JsonResponse({
                'success': True,
                'alert_id': alert.id,
                'message': 'Alerte créée avec succès'
            })
            
        except Device.DoesNotExist:
            return JsonResponse({
                'success': False,
                'error': 'Appareil non trouvé'
            }, status=400)
        except Client.DoesNotExist:
            return JsonResponse({
                'success': False,
                'error': 'Client non trouvé'
            }, status=400)
        except Exception as e:
            return JsonResponse({
                'success': False,
                'error': str(e)
            }, status=400)
    
    return JsonResponse({'error': 'Méthode non autorisée'}, status=405)


def alert_map_detail(request, alert_id):
    alert = get_object_or_404(Alert, id=alert_id)
    
    context = {
        'alert': alert,
        'mapbox_token': settings.MAPBOX_ACCESS_TOKEN,
        'page_title': f'Carte - Alerte #{alert.id}'
    }
    return render(request, 'pages/alertes_incidents/alert_map_detail.html', context)


@login_required
def all_alerts_map(request):
    """Page affichant toutes les alertes sur une carte"""
    if not is_operator(request.user):
        return render(request, 'errors/403.html', status=403)
    
    # Récupérer les paramètres de filtrage optionnels
    status_filter = request.GET.get('status', '')
    type_filter = request.GET.get('type', '')
    date_filter = request.GET.get('date', '')
    
    # QuerySet de base avec les alertes ayant des coordonnées
    alerts = Alert.objects.select_related('client', 'device', 'operator').filter(
        latitude__isnull=False,
        longitude__isnull=False
    )
    
    # Appliquer les filtres
    if status_filter:
        alerts = alerts.filter(status=status_filter)
    if type_filter:
        alerts = alerts.filter(alert_type=type_filter)
    if date_filter:
        today = timezone.now().date()
        if date_filter == 'today':
            alerts = alerts.filter(created_at__date=today)
        elif date_filter == 'yesterday':
            yesterday = today - timedelta(days=1)
            alerts = alerts.filter(created_at__date=yesterday)
        elif date_filter == 'week':
            week_ago = today - timedelta(days=7)
            alerts = alerts.filter(created_at__date__gte=week_ago)
        elif date_filter == 'month':
            month_ago = today - timedelta(days=30)
            alerts = alerts.filter(created_at__date__gte=month_ago)
    
    # Préparer les données pour la carte
    alerts_data = []
    for alert in alerts:
        alerts_data.append({
            'id': alert.id,
            'client_name': f"{alert.client.firstname} {alert.client.lastname}",
            'client_id': alert.client.id,
            'type': alert.alert_type,
            'type_display': alert.get_alert_type_display(),
            'status': alert.status,
            'status_display': alert.get_status_display(),
            'latitude': float(alert.latitude),
            'longitude': float(alert.longitude),
            'created_at': alert.created_at.strftime('%d/%m/%Y %H:%M'),
            'address': alert.location_address or 'Adresse non disponible',
            'operator': alert.operator.get_full_name() if alert.operator else 'Non assigné',
            'device_name': alert.device.name if alert.device else 'N/A'
        })
    
    # Statistiques pour les filtres
    stats = {
        'total': alerts.count(),
        'pending': alerts.filter(status='pending').count(),
        'in_progress': alerts.filter(status='in_progress').count(),
        'resolved': alerts.filter(status='resolved').count(),
        'medical': alerts.filter(alert_type='medical').count(),
    }
    
    context = {
        'alerts': alerts_data,
        'alerts_json': json.dumps(alerts_data),
        'stats': stats,
        'status_filter': status_filter,
        'type_filter': type_filter,
        'date_filter': date_filter,
        'mapbox_token': settings.MAPBOX_ACCESS_TOKEN,
        'page_title': 'Carte des alertes'
    }
    
    return render(request, 'pages/alertes_incidents/all_alerts_map.html', context)