from django.shortcuts import render
from django.contrib.auth.decorators import login_required

#@login_required
def analytics_view(request):
    context = {
        'active_page': 'analytics',
        'page_title': 'Analytics'
    }
    return render(request, 'analytics/analytics.html', context)

#@login_required
def reports_view(request):
    context = {
        'active_page': 'reports',
        'page_title': 'Rapports'
    }
    return render(request, 'analytics/reports.html', context)

#@login_required
def health_trends_view(request):
    context = {
        'active_page': 'health-trends',
        'page_title': 'Tendances Santé'
    }
    return render(request, 'analytics/health_trends.html', context)