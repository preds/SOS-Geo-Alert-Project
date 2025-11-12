from django.shortcuts import render

def dashboard(request):
    context = {
        'page_title': 'Dashboard',
        'active_page': 'dashboard'
    }
    return render(request, 'pages/operators/dashboard.html', context)

def map_view(request):  # Changement de nom pour éviter le conflit
    context = {
        'page_title': 'Carte temps réel',
        'active_page': 'map'
    }
    return render(request, 'pages/monitoring/map.html', context)

def incidents(request):
    context = {
        'page_title': 'Incidents',
        'active_page': 'incidents'
    }
    return render(request, 'pages/operators/incidents.html', context)

def devices(request):
    context = {
        'page_title': 'Appareils',
        'active_page': 'devices'
    }
    return render(request, 'pages/operators/devices.html', context)

def wearers(request):
    context = {
        'page_title': 'Porteurs',
        'active_page': 'wearers'
    }
    return render(request, 'pages/operators/wearers.html', context)

def operators(request):
    context = {
        'page_title': 'Opérateurs',
        'active_page': 'operators',
        
    }
    return render(request, 'pages/administrators/operators.html', context)

def audit_log(request):
    context = {
        'page_title': 'Journal d\'audit',
        'active_page': 'audit-log'
    }
    return render(request, 'pages/administrators/audit_log.html', context)

def settings(request):
    context = {
        'page_title': 'Paramètres',
        'active_page': 'settings'
    }
    return render(request, 'pages/administrators/settings.html', context)