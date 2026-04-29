from django.db.models.signals import post_save
from django.dispatch import receiver
from .models import SnippetRating
from accounts.models import Notification

@receiver(post_save, sender=SnippetRating)
def notify_snippet_rating(sender, instance, created, **kwargs):
    if created:
        Notification.objects.create(
            recipient=instance.snippet.user,
            actor=instance.user,
            verb=f"rated your snippet '{instance.snippet.title}' {instance.stars} stars",
            target_url=f"/vault/snippet/{instance.snippet.pk}/"
        )
