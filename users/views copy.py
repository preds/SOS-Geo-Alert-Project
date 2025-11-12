from django.shortcuts import render, redirect
from django.contrib.auth.decorators import login_required
from django.contrib.auth import login, logout, authenticate
from django.contrib import messages

@login_required
def operators_view(request):
    context = {
        'active_page': 'operators',
        'page_title': 'Opérateurs'
    }
    return render(request, 'users/operators.html', context)

@login_required
def users_view(request):
    context = {
        'active_page': 'users',
        'page_title': 'Utilisateurs'
    }
    return render(request, 'users/users.html', context)

@login_required
def audit_log_view(request):
    context = {
        'active_page': 'audit-log',
        'page_title': 'Journal d\'Audit'
    }
    return render(request, 'users/audit_log.html', context)

@login_required
def system_logs_view(request):
    context = {
        'active_page': 'system-logs',
        'page_title': 'Logs Système'
    }
    return render(request, 'users/system_logs.html', context)

@login_required
def notification_settings_view(request):
    context = {
        'active_page': 'notification-settings',
        'page_title': 'Paramètres de Notification'
    }
    return render(request, 'users/notification_settings.html', context)

@login_required
def escalation_rules_view(request):
    context = {
        'active_page': 'escalation-rules',
        'page_title': 'Règles d\'Escalade'
    }
    return render(request, 'users/escalation_rules.html', context)

@login_required
def api_settings_view(request):
    context = {
        'active_page': 'api-settings',
        'page_title': 'API & Intégrations'
    }
    return render(request, 'users/api_settings.html', context)

@login_required
def profile_view(request):
    context = {
        'active_page': 'profile',
        'page_title': 'Mon Profil'
    }
    return render(request, 'users/profile.html', context)

def login_view(request):
    if request.method == 'POST':
        username = request.POST.get('username')
        password = request.POST.get('password')
        user = authenticate(request, username=username, password=password)
        if user is not None:
            login(request, user)
            return redirect('dashboard')
        else:
            messages.error(request, 'Identifiants invalides')
    return render(request, 'users/login.html')

def logout_view(request):
    logout(request)
    return redirect('login')