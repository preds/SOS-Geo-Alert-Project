from django.shortcuts import render
from django.contrib.auth.decorators import login_required

#@login_required
def safety_zones_view(request):
    context = {
        'active_page': 'safety-zones',
        'page_title': 'Zones de Sécurité'
    }
    return render(request, 'geofencing/safety_zones.html', context)

#@login_required
def geofencing_view(request):
    context = {
        'active_page': 'geofencing',
        'page_title': 'Géofencing'
    }
    return render(request, 'geofencing/geofencing.html', context)

#@login_required
def zone_violations_view(request):
    context = {
        'active_page': 'zone-violations',
        'page_title': 'Violations de Zones'
    }
    return render(request, 'geofencing/zone_violations.html', context)