from django.db.models.signals import post_save
from django.dispatch import receiver
from .models import Reaction, DevLog
from accounts.models import Notification
from snippets.models import Snippet
from reviews.models import Submission
from projects.models import Project

@receiver(post_save, sender=Reaction)
def notify_reaction(sender, instance, created, **kwargs):
    if created:
        Notification.objects.create(
            recipient=instance.log.user,
            actor=instance.user,
            verb=f"reacted {instance.get_reaction_type_display()} to your dev log",
            target_url="/"
        )

@receiver(post_save, sender=Snippet)
def auto_log_snippet(sender, instance, created, **kwargs):
    if created:
        DevLog.objects.create(
            user=instance.user,
            content=f"🚀 Shared a new code snippet in the Vault: '{instance.title}'",
            mood='activity',
            hours=0.5,
            tags=f"vault,{instance.language}",
            target_url=f"/vault/{instance.pk}/"
        )

@receiver(post_save, sender=Submission)
def auto_log_review_request(sender, instance, created, **kwargs):
    if created:
        DevLog.objects.create(
            user=instance.submitter,
            content=f"🔍 Requested a PeerReview for: '{instance.title}'",
            mood='activity',
            hours=1.0,
            tags=f"review,{instance.language}",
            target_url=f"/review/{instance.pk}/"
        )

@receiver(post_save, sender=Project)
def auto_log_project(sender, instance, created, **kwargs):
    if created:
        DevLog.objects.create(
            user=instance.owner,
            content=f"🛠️ Started a new project on BuildBoard: '{instance.title}'",
            mood='activity',
            hours=2.0,
            tags="project,buildboard",
            target_url=f"/board/{instance.pk}/"
        )
