# core/signals.py
from django.db.models.signals import m2m_changed
from django.contrib.auth import get_user_model

User = get_user_model()

def sync_admin_group_and_superuser(sender, instance, action, pk_set, **kwargs):
    """
    Synchronise automatiquement le groupe Administrators avec
    is_staff et is_superuser.
    """
    # Quand on ajoute un utilisateur dans un groupe
    if action == 'post_add':
        if instance.groups.filter(name='Administrators').exists():
            instance.is_staff = True
            instance.is_superuser = True
            instance.save()

    # Quand on retire un utilisateur du groupe Administrators
    if action == 'post_remove':
        if not instance.groups.filter(name='Administrators').exists():
            # Si tu veux retirer les droits quand on retire du groupe :
            instance.is_staff = False
            instance.is_superuser = False
            instance.save()

from django.contrib.auth.models import Group
m2m_changed.connect(sync_admin_group_and_superuser, sender=User.groups.through)
