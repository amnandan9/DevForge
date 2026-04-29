from django.db.models.signals import post_save
from django.dispatch import receiver
from .models import Reaction
from accounts.models import Notification

@receiver(post_save, sender=Reaction)
def notify_reaction(sender, instance, created, **kwargs):
    if created:
        Notification.objects.create(
            recipient=instance.log.user,
            actor=instance.user,
            verb=f"reacted {instance.get_reaction_type_display()} to your dev log",
            target_url="/"
        )
