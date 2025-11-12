from django.shortcuts import render
from django.contrib.auth.decorators import login_required
from django.conf import settings
from alerts.models import Alert  # Importez votre modèle Alert
from django.utils import timezone
import json
# monitoring/views.py
from django.shortcuts import render
from django.contrib.auth.decorators import login_required
from django.conf import settings
from alerts.models import Alert
import json
import random

@login_required
def map_view(request):
    # Récupérer TOUTES les alertes
    active_alerts = Alert.objects.select_related('client', 'device', 'operator').all()
    
    # Préparer les données pour la carte
    alerts_data = []
    for alert in active_alerts:
        # Déterminer les coordonnées - utiliser des coordonnées par défaut si manquantes
        try:
            if alert.latitude is not None and alert.longitude is not None:
                lat = float(alert.latitude)
                lng = float(alert.longitude)
                # Vérifier que les coordonnées sont dans des plages valides
                if not (-90 <= lat <= 90 and -180 <= lng <= 180):
                    raise ValueError("Coordonnées hors limites")
            else:
                # Coordonnées par défaut autour de Ouagadougou avec un peu d'aléatoire
                base_lat = 12.3714
                base_lng = -1.5197
                lat = base_lat + random.uniform(-0.02, 0.02)
                lng = base_lng + random.uniform(-0.02, 0.02)
        except (TypeError, ValueError):
            # En cas d'erreur, utiliser des coordonnées par défaut
            base_lat = 12.3714
            base_lng = -1.5197
            lat = base_lat + random.uniform(-0.02, 0.02)
            lng = base_lng + random.uniform(-0.02, 0.02)
            
        # Déterminer la criticité basée sur le type
        if alert.alert_type == 'medical':
            criticality = 'high'
        elif alert.alert_type == 'security':
            criticality = 'medium'
        else:
            criticality = 'low'
        
        # Préparer la timeline basée sur l'historique de l'alerte
        timeline = []
        if alert.created_at:
            timeline.append({
                'time': alert.created_at.strftime('%H:%M:%S'),
                'action': f'Alerte générée: {alert.get_alert_type_display()}'
            })
        if alert.acknowledged_at and alert.operator:
            timeline.append({
                'time': alert.acknowledged_at.strftime('%H:%M:%S'),
                'action': f'Alerte prise en charge par {alert.operator.get_full_name()}'
            })
        if alert.resolved_at:
            timeline.append({
                'time': alert.resolved_at.strftime('%H:%M:%S'),
                'action': 'Alerte résolue'
            })
        
        # Inverser la timeline pour avoir les événements les plus récents en premier
        timeline.reverse()
        
        alert_data = {
            'id': str(alert.id),
            'title': alert.get_alert_type_display(),
            'type': alert.alert_type or 'other',
            'status': alert.status,
            'status_display': alert.get_status_display(),
            'criticality': criticality,
            'client': f"{alert.client.firstname} {alert.client.lastname}" if alert.client else "Client inconnu",
            'device': alert.device.name if alert.device else "Appareil inconnu",
            'location': [lng, lat],  # Mapbox utilise [longitude, latitude]
            'hr': random.randint(60, 120),  # Valeur aléatoire réaliste
            'spo2': random.randint(90, 99), # Valeur aléatoire réaliste
            'contact': {
                'name': f"{alert.client.firstname} {alert.client.lastname}" if alert.client else "Contact inconnu",
                'phone': getattr(alert.client, 'phone', '+226 00 00 00 00') if alert.client else "+226 00 00 00 00"
            },
            'timeline': timeline,
            'operator': alert.operator.get_full_name() if alert.operator else "Non assigné",
            'created_at': alert.created_at.strftime('%d/%m/%Y %H:%M') if alert.created_at else "Date inconnue"
        }
        
        alerts_data.append(alert_data)
    
    # Convertir en JSON en s'assurant qu'il est safe pour le template
    from django.core.serializers.json import DjangoJSONEncoder
    alerts_data_json = json.dumps(alerts_data, ensure_ascii=False, cls=DjangoJSONEncoder)
    
    context = {
        'active_page': 'map',
        'page_title': 'Carte temps réel',
        'MAPBOX_ACCESS_TOKEN': settings.MAPBOX_ACCESS_TOKEN,
        'alerts_data_json': alerts_data_json,
        'alerts_count': len(alerts_data)
    }
    
    return render(request, 'pages/monitoring/map.html', context)

@login_required
def health_monitoring_view(request):
    context = {
        'active_page': 'health-monitoring',
        'page_title': 'Surveillance Santé',
        'MAPBOX_ACCESS_TOKEN': settings.MAPBOX_ACCESS_TOKEN
    }
    return render(request, 'pages/monitoring/health_monitoring.html', context)

@login_required
def health_monitoring_view(request):
    context = {
        'active_page': 'health-monitoring',
        'page_title': 'Surveillance Santé',
        'MAPBOX_ACCESS_TOKEN': settings.MAPBOX_ACCESS_TOKEN
    }
    return render(request, 'monitoring/health_monitoring.html', context)