from django.core.management.base import BaseCommand
from django.contrib.auth.models import User, Group

class Command(BaseCommand):
    help = "Crée les groupes et les utilisateurs orion, operators, viewer"

    def handle(self, *args, **kwargs):
        # Groupes à créer
        groups = {
            'Administrators': 'orion',
            'Operators': 'operators',
            'Viewers': 'viewer'
        }

        # Création des groupes
        for group_name in groups.keys():
            Group.objects.get_or_create(name=group_name)

        # Création des utilisateurs avec mot de passe 'root'
        for group_name, username in groups.items():
            user, created = User.objects.get_or_create(username=username)
            if created:
                user.set_password('root')
                user.is_staff = True
                user.is_superuser = (username == 'orion')  # seul orion est superuser
                user.save()
                self.stdout.write(self.style.SUCCESS(f"✅ Utilisateur '{username}' créé"))

            # Ajout au groupe
            group = Group.objects.get(name=group_name)
            user.groups.add(group)
            self.stdout.write(self.style.SUCCESS(f"👥 '{username}' ajouté au groupe '{group_name}'"))
