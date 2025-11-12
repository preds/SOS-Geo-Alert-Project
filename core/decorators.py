# core/decorators.py
from django.core.exceptions import PermissionDenied
from django.contrib.auth.views import redirect_to_login

def group_required(group_name):
    """
    Retourne un décorateur qui autorise uniquement les utilisateurs
    appartenant au groupe `group_name` ou superusers.
    """
    def decorator(view_func):
        def _wrapped_view(request, *args, **kwargs):
            user = request.user
            if not user.is_authenticated:
                return redirect_to_login(request.get_full_path())

            if user.is_superuser:  # superuser = tout accès
                return view_func(request, *args, **kwargs)

            if user.groups.filter(name=group_name).exists():
                return view_func(request, *args, **kwargs)

            raise PermissionDenied  # 403 interdit
        return _wrapped_view
    return decorator

# Décorateurs prêts à l’emploi :
def admin_required(view_func):
    """Autorise uniquement Administrators ou superusers."""
    return group_required('Administrators')(view_func)

def operator_required(view_func):
    """Autorise uniquement Operators ou superusers."""
    return group_required('Operators')(view_func)

def viewer_required(view_func):
    """Autorise uniquement Viewers ou superusers."""
    return group_required('Viewers')(view_func)
