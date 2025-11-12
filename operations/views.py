from django.shortcuts import render
from django.contrib.auth.decorators import login_required, user_passes_test
from django.utils import timezone

from .models import OperatorShift, Intervention
from alerts.models import Alert

def is_operator(user):
    return user.groups.filter(name='Operators').exists() or user.is_staff

@login_required
def operations_dashboard(request):
    """Tableau de bord principal des opérations"""
    if not is_operator(request.user):
        return render(request, 'errors/403.html', status=403)
    
    # Alertes en cours
    active_alerts = Alert.objects.filter(
        status__in=['pending', 'in_progress']
    ).select_related('client', 'device')
    
    # Interventions en cours
    active_interventions = Intervention.objects.filter(
        status__in=['dispatched', 'on_site']
    ).select_related('alert__client')
    
    # Shifts actuels
    current_shifts = OperatorShift.objects.filter(
        start_time__lte=timezone.now(),
        end_time__gte=timezone.now(),
        is_active=True
    )
    
    context = {
        'active_alerts': active_alerts,
        'active_interventions': active_interventions,
        'current_shifts': current_shifts,
        'page_title': 'Tableau de bord des opérations'
    }
    return render(request, 'pages/operations/dashboard.html', context)

@login_required
def interventions_list(request):
    """Liste des interventions"""
    if not is_operator(request.user):
        return render(request, 'errors/403.html', status=403)
    
    interventions = Intervention.objects.select_related(
        'alert__client', 'alert__device'
    ).all().order_by('-created_at')
    
    context = {
        'interventions': interventions,
        'page_title': 'Gestion des interventions'
    }
    return render(request, 'pages/operations/interventions.html', context)

@login_required
def start_shift(request):
    """Démarrer un shift pour un opérateur"""
    if not is_operator(request.user):
        return JSONResponse({'error': 'Non autorisé'}, status=403)
    
    if request.method == 'POST':
        # Vérifier s'il y a déjà un shift actif
        current_shift = OperatorShift.objects.filter(
            operator=request.user,
            end_time__gte=timezone.now(),
            is_active=True
        ).first()
        
        if current_shift:
            return JsonResponse({'error': 'Vous avez déjà un shift actif'})
        
        # Créer un nouveau shift (8 heures par défaut)
        end_time = timezone.now() + timezone.timedelta(hours=8)
        shift = OperatorShift.objects.create(
            operator=request.user,
            start_time=timezone.now(),
            end_time=end_time
        )
        
        return JsonResponse({
            'success': True,
            'shift_id': shift.id,
            'end_time': end_time.strftime('%H:%M')
        })
    
    return JsonResponse({'error': 'Méthode non autorisée'}, status=405)