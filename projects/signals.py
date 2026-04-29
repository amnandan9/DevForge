from django.db.models.signals import post_save
from django.dispatch import receiver
from .models import ProjectVote, CollabRequest
from accounts.models import Notification

@receiver(post_save, sender=ProjectVote)
def notify_project_vote(sender, instance, created, **kwargs):
    if created:
        Notification.objects.create(
            recipient=instance.project.owner,
            actor=instance.user,
            verb=f"upvoted your project '{instance.project.title}'",
            target_url=f"/board/project/{instance.project.pk}/"
        )

@receiver(post_save, sender=CollabRequest)
def notify_collab_request(sender, instance, created, **kwargs):
    if created:
        Notification.objects.create(
            recipient=instance.project.owner,
            actor=instance.sender,
            verb=f"requested to collaborate on '{instance.project.title}'",
            target_url=f"/board/project/{instance.project.pk}/"
        )
