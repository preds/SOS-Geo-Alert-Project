from django.shortcuts import redirect
from django.urls import reverse

class AuthRequiredMiddleware:
    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        if not request.user.is_authenticated and request.path not in [reverse('login'), '/']:
            return redirect('login')
        return self.get_response(request)
    
class AdminStatusMiddleware:
    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        # Ajouter is_administrateur à la request
        request.is_administrateur = request.user.is_staff or request.user.is_superuser
        
        response = self.get_response(request)
        return response