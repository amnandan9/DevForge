from django.db.models.signals import post_save, pre_save, post_delete
from django.dispatch import receiver
from django.utils import timezone
from datetime import timedelta
from django.apps import apps
from django.contrib.auth import get_user_model

User = get_user_model()

POINTS = {
    'LOG_CREATED': 2,
    'SNIPPET_CREATED': 5,
    'SNIPPET_STARRED': 3,
    'SNIPPET_FORKED': 10,
    'REVIEW_CREATED': 5,
    'REVIEW_APPROVED': 15,
    'REVIEW_UPVOTE': 2,
    'REVIEW_DOWNVOTE': -2,
    'PROJECT_POSTED': 10,
    'PROJECT_UPVOTE': 1,
}

from accounts.utils import update_user_streak

@receiver(pre_save, sender='snippets.Snippet')
def save_snippet_version(sender, instance, **kwargs):
    if not instance.pk:
        return
    try:
        old = sender.objects.get(pk=instance.pk)
    except sender.DoesNotExist:
        return
        
    if old.code != instance.code:
        SnippetVersion = apps.get_model('snippets', 'SnippetVersion')
        latest = SnippetVersion.objects.filter(snippet=instance).count()
        SnippetVersion.objects.create(
            snippet=instance,
            code=old.code,
            version_number=latest + 1,
            change_note="Auto-saved before edit"
        )

@receiver(post_save, sender='logs.DevLog')
def devlog_activity_handler(sender, instance, created, **kwargs):
    if created:
        user = instance.user
        user.reputation += POINTS['LOG_CREATED']
        update_user_streak(user)
        user.save(update_fields=['reputation'])

@receiver(post_save, sender='snippets.Snippet')
def snippet_activity_handler(sender, instance, created, **kwargs):
    if created:
        user = instance.user
        user.reputation += POINTS['SNIPPET_CREATED']
        update_user_streak(user)
        user.save(update_fields=['reputation'])

@receiver(post_save, sender='reviews.Review')
def review_activity_handler(sender, instance, created, **kwargs):
    if created:
        user = instance.reviewer
        user.reputation += POINTS['REVIEW_CREATED']
        update_user_streak(user)
        user.save(update_fields=['reputation'])
        
        # Check badges
        Badge = apps.get_model('accounts', 'Badge')
        reviews_count = sender.objects.filter(reviewer=user).count()
        if reviews_count == 5:
            Badge.objects.get_or_create(user=user, name='Helpful Reviewer', language='All')

@receiver(post_save, sender='projects.Project')
def project_activity_handler(sender, instance, created, **kwargs):
    if created:
        user = instance.owner
        user.reputation += POINTS['PROJECT_POSTED']
        update_user_streak(user)
        user.save(update_fields=['reputation'])

@receiver(post_save, sender='reviews.Vote')
def review_vote_points(sender, instance, created, **kwargs):
    if created:
        reviewer = instance.review.reviewer
        if instance.is_upvote:
            reviewer.reputation += POINTS['REVIEW_UPVOTE']
            instance.review.vote_score += 1
        else:
            reviewer.reputation += POINTS['REVIEW_DOWNVOTE']
            instance.review.vote_score -= 1
        reviewer.save(update_fields=['reputation'])
        instance.review.save(update_fields=['vote_score'])

@receiver(post_delete, sender='reviews.Vote')
def review_vote_removed(sender, instance, **kwargs):
    reviewer = instance.review.reviewer
    if instance.is_upvote:
        reviewer.reputation -= POINTS['REVIEW_UPVOTE']
        instance.review.vote_score -= 1
    else:
        reviewer.reputation -= POINTS['REVIEW_DOWNVOTE']
        instance.review.vote_score += 1
    reviewer.save(update_fields=['reputation'])
    instance.review.save(update_fields=['vote_score'])

@receiver(post_save, sender=User)
def check_reputation_badges(sender, instance, **kwargs):
    Badge = apps.get_model('accounts', 'Badge')
    # 1K Reputation Club
    if instance.reputation >= 1000:
        Badge.objects.get_or_create(user=instance, name='1K Reputation Club', language='Universal')
    
    # 5K Legend
    if instance.reputation >= 5000:
        Badge.objects.get_or_create(user=instance, name='5K Legend', language='Universal')
