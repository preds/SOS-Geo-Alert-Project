from django.shortcuts import render, get_object_or_404, redirect
from django.contrib.auth.decorators import login_required, user_passes_test
from django.contrib import messages
from django.db.models import Q, Count, Case, When, IntegerField
from django.utils import timezone
from django.core.paginator import Paginator
from datetime import datetime, timedelta
from .models import SubscriptionPlan, ClientSubscription, SubscriptionHistory
from clients.models import Client

def is_administrateur(user):
    return user.is_authenticated and user.is_staff

@login_required
@user_passes_test(is_administrateur)
def subscription_list(request):
    """
    Vue pour lister tous les abonnements avec filtres et pagination
    """
    # Récupérer les paramètres de filtrage
    search_query = request.GET.get('search', '')
    status_filter = request.GET.get('status', '')
    plan_filter = request.GET.get('plan', '')
    date_filter = request.GET.get('date', '')
    current_tab = request.GET.get('tab', 'all')
    sort = request.GET.get('sort', '-created_at')
    page_size = int(request.GET.get('page_size', 25))
    
    # Base queryset
    subscriptions = ClientSubscription.objects.select_related(
        'client', 'plan'
    ).prefetch_related('history')
    
    # Appliquer les filtres
    if search_query:
        subscriptions = subscriptions.filter(
            Q(client__firstname__icontains=search_query) |
            Q(client__lastname__icontains=search_query) |
            Q(client__email__icontains=search_query) |
            Q(client__telephone__icontains=search_query)
        )
    
    if status_filter:
        subscriptions = subscriptions.filter(status=status_filter)
    
    if plan_filter:
        subscriptions = subscriptions.filter(plan_id=plan_filter)
    
    # Filtre par date
    today = timezone.now().date()
    if date_filter:
        if date_filter == 'today':
            subscriptions = subscriptions.filter(end_date=today)
        elif date_filter == 'week':
            start_week = today
            end_week = today + timedelta(days=7)
            subscriptions = subscriptions.filter(end_date__range=[start_week, end_week])
        elif date_filter == 'month':
            start_month = today
            end_month = today + timedelta(days=30)
            subscriptions = subscriptions.filter(end_date__range=[start_month, end_month])
        elif date_filter == 'next_month':
            start_next_month = today + timedelta(days=31)
            end_next_month = today + timedelta(days=60)
            subscriptions = subscriptions.filter(end_date__range=[start_next_month, end_next_month])
    
    # Filtre par onglet
    if current_tab == 'active':
        subscriptions = subscriptions.filter(status='active')
    elif current_tab == 'expiring':
        expiry_date = today + timedelta(days=30)
        subscriptions = subscriptions.filter(
            status='active',
            end_date__lte=expiry_date,
            end_date__gte=today
        )
    elif current_tab == 'expired':
        subscriptions = subscriptions.filter(status='expired')
    elif current_tab == 'pending':
        subscriptions = subscriptions.filter(status='pending')
    
    # Tri
    subscriptions = subscriptions.order_by(sort)
    
    # Calcul des statistiques
    stats = {
        'total': ClientSubscription.objects.count(),
        'active': ClientSubscription.objects.filter(status='active').count(),
        'expired': ClientSubscription.objects.filter(status='expired').count(),
        'pending': ClientSubscription.objects.filter(status='pending').count(),
        'expiring_soon': ClientSubscription.objects.filter(
            status='active',
            end_date__lte=today + timedelta(days=30),
            end_date__gte=today
        ).count(),
    }
    
    # Pagination
    paginator = Paginator(subscriptions, page_size)
    page_number = request.GET.get('page', 1)
    page_obj = paginator.get_page(page_number)
    
    # Liste des formules pour le filtre
    subscription_plans = SubscriptionPlan.objects.filter(is_active=True)
    
    context = {
        'subscriptions': page_obj,
        'stats': stats,
        'current_tab': current_tab,
        'search_query': search_query,
        'status_filter': status_filter,
        'plan_filter': plan_filter,
        'date_filter': date_filter,
        'subscription_plans': subscription_plans,
        'is_administrateur': True,
    }
    
    return render(request, 'pages/administrators/subscriptions/subscriptions.html', context)

@login_required
@user_passes_test(is_administrateur)
def subscription_detail(request, pk):
    """
    Vue pour afficher les détails d'un abonnement
    """
    subscription = get_object_or_404(
        ClientSubscription.objects.select_related('client', 'plan')
        .prefetch_related('history'), 
        pk=pk
    )
    
    context = {
        'subscription': subscription,
        'is_administrateur': True,
    }
    
    return render(request, 'pages/administrators/subscriptions/subscription_detail.html', context)

@login_required
@user_passes_test(is_administrateur)
def subscription_create(request):
    """
    Vue pour créer un nouvel abonnement
    """
    if request.method == 'POST':
        try:
            client_id = request.POST.get('client')
            plan_id = request.POST.get('plan')
            start_date = request.POST.get('start_date')
            end_date = request.POST.get('end_date')
            payment_status = request.POST.get('payment_status', 'pending')
            auto_renew = request.POST.get('auto_renew') == 'on'
            
            client = get_object_or_404(Client, pk=client_id)
            plan = get_object_or_404(SubscriptionPlan, pk=plan_id)
            
            # Vérifier si le client a déjà un abonnement actif
            existing_active = ClientSubscription.objects.filter(
                client=client,
                status='active'
            ).exists()
            
            if existing_active:
                messages.warning(request, f"Le client {client} a déjà un abonnement actif.")
                return redirect('subscriptions:subscription_create')
            
            subscription = ClientSubscription(
                client=client,
                plan=plan,
                start_date=start_date,
                end_date=end_date,
                payment_status=payment_status,
                auto_renew=auto_renew,
                notify_before_expiry=True
            )
            
            # Si le paiement est marqué comme payé, activer l'abonnement
            if payment_status == 'paid':
                subscription.status = 'active'
                subscription.payment_date = timezone.now()
            
            subscription.save()
            
            messages.success(request, f"Abonnement créé avec succès pour {client}.")
            return redirect('subscriptions:subscription_list')
            
        except Exception as e:
            messages.error(request, f"Erreur lors de la création de l'abonnement : {str(e)}")
    
    # GET request - afficher le formulaire
    clients = Client.objects.filter(is_active=True).order_by('firstname', 'lastname')
    plans = SubscriptionPlan.objects.filter(is_active=True)
    
    # Date par défaut : aujourd'hui pour début, +1 an pour fin
    today = timezone.now().date()
    default_end_date = today + timedelta(days=365)
    
    context = {
        'clients': clients,
        'plans': plans,
        'default_start_date': today,
        'default_end_date': default_end_date,
        'is_administrateur': True,
    }
    
    return render(request, 'pages/administrators/subscriptions/subscription_form.html', context)

@login_required
@user_passes_test(is_administrateur)
def subscription_edit(request, pk):
    """
    Vue pour modifier un abonnement existant
    """
    subscription = get_object_or_404(ClientSubscription, pk=pk)
    
    if request.method == 'POST':
        try:
            plan_id = request.POST.get('plan')
            start_date = request.POST.get('start_date')
            end_date = request.POST.get('end_date')
            status = request.POST.get('status')
            payment_status = request.POST.get('payment_status')
            auto_renew = request.POST.get('auto_renew') == 'on'
            notify_before_expiry = request.POST.get('notify_before_expiry') == 'on'
            
            plan = get_object_or_404(SubscriptionPlan, pk=plan_id)
            
            subscription.plan = plan
            subscription.start_date = start_date
            subscription.end_date = end_date
            subscription.status = status
            subscription.payment_status = payment_status
            subscription.auto_renew = auto_renew
            subscription.notify_before_expiry = notify_before_expiry
            
            # Mettre à jour la date de paiement si le statut passe à payé
            if payment_status == 'paid' and subscription.payment_status != 'paid':
                subscription.payment_date = timezone.now()
            
            subscription.save()
            
            messages.success(request, f"Abonnement modifié avec succès.")
            return redirect('subscriptions:subscription_detail', pk=subscription.pk)
            
        except Exception as e:
            messages.error(request, f"Erreur lors de la modification : {str(e)}")
    
    # GET request - afficher le formulaire
    plans = SubscriptionPlan.objects.filter(is_active=True)
    
    context = {
        'subscription': subscription,
        'plans': plans,
        'is_administrateur': True,
    }
    
    return render(request, 'pages/administrators/subscriptions/subscription_form.html', context)

@login_required
@user_passes_test(is_administrateur)
def subscription_activate(request, pk):
    """
    Vue pour activer un abonnement
    """
    subscription = get_object_or_404(ClientSubscription, pk=pk)
    
    if subscription.payment_status == 'paid':
        subscription.status = 'active'
        subscription.save()
        
        # Créer une entrée d'historique
        SubscriptionHistory.objects.create(
            subscription=subscription,
            action='activated',
            description="Abonnement activé manuellement"
        )
        
        messages.success(request, f"Abonnement activé avec succès.")
    else:
        messages.error(request, "Impossible d'activer un abonnement non payé.")
    
    return redirect('subscriptions:subscription_detail', pk=pk)

@login_required
@user_passes_test(is_administrateur)
def subscription_suspend(request, pk):
    """
    Vue pour suspendre un abonnement
    """
    subscription = get_object_or_404(ClientSubscription, pk=pk)
    
    subscription.status = 'suspended'
    subscription.save()
    
    # Créer une entrée d'historique
    SubscriptionHistory.objects.create(
        subscription=subscription,
        action='suspended',
        description="Abonnement suspendu manuellement"
    )
    
    messages.warning(request, f"Abonnement suspendu.")
    return redirect('subscriptions:subscription_detail', pk=pk)

@login_required
@user_passes_test(is_administrateur)
def subscription_cancel(request, pk):
    """
    Vue pour annuler un abonnement
    """
    subscription = get_object_or_404(ClientSubscription, pk=pk)
    
    subscription.status = 'cancelled'
    subscription.auto_renew = False
    subscription.save()
    
    # Créer une entrée d'historique
    SubscriptionHistory.objects.create(
        subscription=subscription,
        action='cancelled',
        description="Abonnement annulé manuellement"
    )
    
    messages.info(request, f"Abonnement annulé.")
    return redirect('subscriptions:subscription_detail', pk=pk)

@login_required
@user_passes_test(is_administrateur)
def check_subscriptions_status(request):
    """
    Vue pour exécuter manuellement la vérification des abonnements
    """
    from .models import ClientSubscription
    from django.utils import timezone
    
    today = timezone.now().date()
    updated_count = 0
    
    # Désactiver les abonnements expirés
    expired_subscriptions = ClientSubscription.objects.filter(
        end_date__lt=today,
        status__in=['active', 'pending']
    )
    
    for subscription in expired_subscriptions:
        old_status = subscription.status
        subscription.status = 'expired'
        subscription.save()
        
        # Créer une entrée d'historique
        SubscriptionHistory.objects.create(
            subscription=subscription,
            action='expired',
            description=f"Abonnement expiré automatiquement (statut précédent: {old_status})"
        )
        
        updated_count += 1
    
    messages.success(request, f"Vérification terminée. {updated_count} abonnements mis à jour.")
    return redirect('subscriptions:subscription_list')