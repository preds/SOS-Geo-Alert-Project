# views.py
from django.core.paginator import Paginator, EmptyPage, PageNotAnInteger
from django.db.models import Q
from django.contrib import messages
from django.contrib.auth.models import User, Group
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required, user_passes_test
from .forms import UserForm

@login_required
def users(request):
    # Récupérer les paramètres de filtrage
    search_query = request.GET.get('search', '')
    role_filter = request.GET.get('role', '')
    status_filter = request.GET.get('status', '')
    
    # Filtrer les utilisateurs
    users_list = User.objects.all().order_by('last_name', 'first_name')
    
    if search_query:
        users_list = users_list.filter(
            Q(first_name__icontains=search_query) |
            Q(last_name__icontains=search_query) |
            Q(username__icontains=search_query) |
            Q(email__icontains=search_query)
        )
    
    if status_filter == 'active':
        users_list = users_list.filter(is_active=True)
    elif status_filter == 'inactive':
        users_list = users_list.filter(is_active=False)
    
    # Pagination
    paginator = Paginator(users_list, 3)
    page_number = request.GET.get('page')
    
    try:
        users_page = paginator.page(page_number)
    except PageNotAnInteger:
        users_page = paginator.page(1)
    except EmptyPage:
        users_page = paginator.page(paginator.num_pages)
    
    context = {
        'users': users_page,
        'search_query': search_query,
        'role_filter': role_filter,
        'status_filter': status_filter,
         'page_title': 'Gestion des Utilisateurs'
    }
    
    return render(request, 'pages/administrators/users/users.html', context)

@login_required
@user_passes_test(lambda u: u.is_superuser)
def add_user(request):
    if request.method == 'POST':
        form = UserForm(request.POST)
        if form.is_valid():
            try:
                user = form.save()
                messages.success(request, f"L'utilisateur {user.get_full_name()} a été créé avec succès.")
                return redirect('users:users')
            except Exception as e:
                messages.error(request, f"Une erreur s'est produite : {str(e)}")
    else:
        form = UserForm()
    
    return render(request, 'pages/administrators/users/add_user.html', {'form': form})

@login_required
@user_passes_test(lambda u: u.is_superuser)
def edit_user(request, user_id):
    user = get_object_or_404(User, id=user_id)
    
    if request.method == 'POST':
        form = UserForm(request.POST, instance=user)
        if form.is_valid():
            try:
                user = form.save()
                messages.success(request, f"L'utilisateur {user.get_full_name()} a été modifié avec succès.")
                return redirect('users:users')
            except Exception as e:
                messages.error(request, f"Une erreur s'est produite : {str(e)}")
    else:
        # Pré-remplir le rôle
        initial_data = {}
        if user.is_superuser:
            initial_data['role'] = 'admin'
        elif user.groups.filter(name='Operators').exists():
            initial_data['role'] = 'operator'
        elif user.groups.filter(name='Viewers').exists():
            initial_data['role'] = 'viewer'
        
        form = UserForm(instance=user, initial=initial_data)
        form.fields['password'].required = False
        form.fields['confirm_password'].required = False
    
    return render(request, 'pages/administrators/users/edit_user.html', {'form': form, 'user': user})

@login_required
@user_passes_test(lambda u: u.is_superuser)
def toggle_user(request, user_id):
    user = get_object_or_404(User, id=user_id)
    
    if request.method == 'POST':
        action = request.POST.get('action')
        
        if action == 'activate':
            user.is_active = True
            messages.success(request, f"L'utilisateur {user.get_full_name()} a été activé.")
        elif action == 'deactivate':
            user.is_active = False
            messages.success(request, f"L'utilisateur {user.get_full_name()} a été désactivé.")
        
        user.save()
    
    return redirect('users:users')

@login_required
@user_passes_test(lambda u: u.is_superuser)
def delete_user(request, user_id):
    user = get_object_or_404(User, id=user_id)
    
    if request.method == 'POST':
        if user != request.user:
            user_name = user.get_full_name()
            user.delete()
            messages.success(request, f"L'utilisateur {user_name} a été supprimé.")
        else:
            messages.error(request, "Vous ne pouvez pas supprimer votre propre compte.")
    
    return redirect('users:users')