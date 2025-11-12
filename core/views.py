from django.shortcuts import render, redirect
from django.contrib.auth.decorators import login_required
from django.contrib.auth import authenticate, login
from django.contrib.auth.views import LoginView
from django.contrib import messages
from django.utils.decorators import method_decorator
from django.views.decorators.csrf import csrf_protect, ensure_csrf_cookie
from django.views.decorators.debug import sensitive_post_parameters
from django.middleware.csrf import get_token
from django.contrib.auth.models import User
from django.db.models import Q
from django.http import JsonResponse
from django.conf import settings  # Gardez cet import en haut

from .export_utils import ExportManager, EXPORTERS
from users.forms import UserForm

class CustomLoginView(LoginView):
    template_name = 'registration/login.html'
    redirect_authenticated_user = True
    
    @method_decorator(ensure_csrf_cookie)
    @method_decorator(sensitive_post_parameters('password'))
    @method_decorator(csrf_protect)
    def dispatch(self, request, *args, **kwargs):
        if self.redirect_authenticated_user and self.request.user.is_authenticated:
            return redirect(self.get_success_url())
        return super().dispatch(request, *args, **kwargs)
    
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['csrf_token'] = get_token(self.request)
        context['page_title'] = 'Connexion'
        return context
    
    def form_valid(self, form):
        username = form.cleaned_data.get('username')
        messages.success(self.request, f'Bienvenue {username} !')
        return super().form_valid(form)
    
    def form_invalid(self, form):
        username = self.request.POST.get('username')
        password = self.request.POST.get('password')
        
        try:
            user = User.objects.get(
                Q(username__iexact=username) | 
                Q(email__iexact=username)
            )
            if user.check_password(password) and not user.is_active:
                messages.error(self.request, 'Votre compte est désactivé. Contactez un administrateur.')
            else:
                messages.error(self.request, 'Identifiants incorrects. Veuillez réessayer.')
        except User.DoesNotExist:
            messages.error(self.request, 'Identifiants incorrects. Veuillez réessayer.')
        except User.MultipleObjectsReturned:
            messages.error(self.request, 'Identifiants incorrects. Veuillez réessayer.')
            
        return self.render_to_response(self.get_context_data(form=form))
    
    def get_success_url(self):
        return '/dashboard/'

def handler404(request, exception):
    return render(request, '404.html', status=404)

def handler500(request):
    return render(request, '500.html', status=500)

@login_required
def dashboard(request):
    # Debug temporaire
    print(f"Type de settings: {type(settings)}")
    print(f"Attributs de settings: {dir(settings)}")
    
    # Vérifiez si le token Mapbox est configuré
    mapbox_token = getattr(settings, 'MAPBOX_ACCESS_TOKEN', '')
    print(f"MAPBOX_ACCESS_TOKEN: {mapbox_token}")
    
    context = {
        'page_title': 'Dashboard',
        'active_page': 'dashboard',
        'MAPBOX_ACCESS_TOKEN': mapbox_token,
    }
    return render(request, 'pages/dashboard/dashboard.html', context)

@login_required
def operators(request):
    context = {
        'page_title': 'Opérateurs',
        'active_page': 'operators',
    }
    return render(request, 'pages/administrators/operators.html', context)

@login_required
def audit_log(request):
    context = {
        'page_title': 'Journal d\'audit',
        'active_page': 'audit-log'
    }
    return render(request, 'pages/administrators/audit_log.html', context)

@login_required
def users(request):
    context = {
        'page_title': 'Utilisateurs',
        'active_page': 'users'
    }
    return render(request, 'pages/administrators/users.html', context)

# CORRECTION : Renommez cette fonction pour éviter le conflit
@login_required 
def app_settings(request):  # Changé de 'settings' à 'app_settings'
    context = {
        'page_title': 'Paramètres',
        'active_page': 'settings'
    }
    return render(request, 'pages/administrators/settings.html', context)

@login_required 
def add_new_user(request):
    if request.method == 'POST':
        form = UserForm(request.POST)
        if form.is_valid():
            try:
                user = form.save()
                messages.success(request, f'Utilisateur {user.username} créé avec succès!')
                return redirect('users')
            except Exception as e:
                messages.error(request, f'Erreur lors de la création: {str(e)}')
        else:
            messages.error(request, 'Veuillez corriger les erreurs ci-dessous.')
    else:
        form = UserForm()
    
    context = {
        'page_title': 'Ajouter un Nouvel Utilisateur',
        'active_page': 'nouvel_utilisateur',
        'form': form
    }
    return render(request, 'pages/administrators/add_user.html', context)

def export_data(request, model_type, format_type):
    """
    Vue centrale pour exporter les données
    """
    if model_type not in EXPORTERS:
        return JsonResponse({'error': 'Type de modèle non supporté'}, status=400)
    
    if format_type not in ['csv', 'excel', 'pdf']:
        return JsonResponse({'error': 'Format non supporté'}, status=400)
    
    try:
        exporter_class = EXPORTERS[model_type]
        headers, data = exporter_class.get_export_data(format_type)
        
        filename = f"{model_type}_export"
        
        if format_type == 'csv':
            response = ExportManager.export_csv(headers, data, filename)
        elif format_type == 'excel':
            response = ExportManager.export_excel(headers, data, filename)
        elif format_type == 'pdf':
            response = ExportManager.export_pdf(headers, data, filename, f"Export {model_type}")
        
        return response
        
    except Exception as e:
        return JsonResponse({'error': str(e)}, status=500)