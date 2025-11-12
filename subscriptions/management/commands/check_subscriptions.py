from django.core.management.base import BaseCommand
from django.utils import timezone
from django.conf import settings
from subscriptions.models import ClientSubscription
from datetime import timedelta
import logging

logger = logging.getLogger(__name__)

class Command(BaseCommand):
    help = 'Vérifie et met à jour le statut des abonnements'

    def handle(self, *args, **options):
        self.stdout.write('Début de la vérification des abonnements...')
        
        today = timezone.now().date()
        
        # Désactiver les abonnements expirés
        expired_subscriptions = ClientSubscription.objects.filter(
            end_date__lt=today,
            status__in=['active', 'pending']
        )
        
        expired_count = expired_subscriptions.count()
        for subscription in expired_subscriptions:
            subscription.status = 'expired'
            subscription.save()
            logger.info(f"Abonnement {subscription.id} expiré pour {subscription.client}")
        
        # Notifier les abonnements qui expirent bientôt (30 jours)
        expiry_notice_date = today + timedelta(days=30)
        expiring_soon = ClientSubscription.objects.filter(
            end_date=expiry_notice_date,
            status='active',
            notify_before_expiry=True
        )
        
        for subscription in expiring_soon:
            # Ici vous pouvez envoyer un email de notification
            logger.info(f"Abonnement {subscription.id} expire bientôt pour {subscription.client}")
        
        self.stdout.write(
            self.style.SUCCESS(
                f'Vérification terminée. {expired_count} abonnements expirés.'
            )
        )