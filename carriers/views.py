from django.shortcuts import render
from django.contrib.auth.decorators import login_required

#@login_required
def wearers_view(request):
    context = {
        'active_page': 'wearers',
        'page_title': 'Porteurs'
    }
    return render(request, 'carriers/wearers.html', context)

#@login_required
def emergency_contacts_view(request):
    context = {
        'active_page': 'emergency-contacts',
        'page_title': 'Contacts d\'Urgence'
    }
    return render(request, 'carriers/emergency_contacts.html', context)