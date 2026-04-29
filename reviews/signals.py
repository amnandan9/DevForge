from django.db.models.signals import post_save
from django.dispatch import receiver
from .models import Review, Vote, SubmissionVote
from accounts.models import Notification

@receiver(post_save, sender=Review)
def notify_review(sender, instance, created, **kwargs):
    if created:
        Notification.objects.create(
            recipient=instance.submission.submitter,
            actor=instance.reviewer,
            verb=f"reviewed your submission '{instance.submission.title}'",
            target_url=f"/review/submission/{instance.submission.pk}/"
        )

@receiver(post_save, sender=Vote)
def notify_review_vote(sender, instance, created, **kwargs):
    if created:
        Notification.objects.create(
            recipient=instance.review.reviewer,
            actor=instance.user,
            verb=f"{'upvoted' if instance.is_upvote else 'downvoted'} your review on '{instance.review.submission.title}'",
            target_url=f"/review/submission/{instance.review.submission.pk}/"
        )

@receiver(post_save, sender=SubmissionVote)
def notify_submission_vote(sender, instance, created, **kwargs):
    if created:
        Notification.objects.create(
            recipient=instance.submission.submitter,
            actor=instance.user,
            verb=f"upvoted your review request '{instance.submission.title}'",
            target_url=f"/review/submission/{instance.submission.pk}/"
        )
