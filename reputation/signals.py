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

@receiver(post_save, sender='logs.DevLog')
def update_streak_and_points(sender, instance, created, **kwargs):
    if not created:
        return
    user = instance.user
    today = timezone.now().date()
    
    # Points
    user.reputation += POINTS['LOG_CREATED']
    
    # Streak logic
    if user.last_log_date == today:
        user.save(update_fields=['reputation'])
        return
        
    if user.last_log_date == today - timedelta(days=1):
        user.current_streak += 1
    else:
        user.current_streak = 1
        
    user.longest_streak = max(user.longest_streak, user.current_streak)
    user.last_log_date = today
    user.save(update_fields=['reputation', 'current_streak', 'longest_streak', 'last_log_date'])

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

@receiver(post_save, sender='snippets.Snippet')
def snippet_created_points(sender, instance, created, **kwargs):
    if created:
        instance.user.reputation += POINTS['SNIPPET_CREATED']
        instance.user.save(update_fields=['reputation'])

@receiver(post_save, sender='reviews.Review')
def review_created_points(sender, instance, created, **kwargs):
    if created:
        instance.reviewer.reputation += POINTS['REVIEW_CREATED']
        instance.reviewer.save(update_fields=['reputation'])
        
        # Check badges (Example: 5 reviews unlocks badge)
        Badge = apps.get_model('accounts', 'Badge')
        reviews_count = sender.objects.filter(reviewer=instance.reviewer).count()
        if reviews_count == 5:
            Badge.objects.get_or_create(user=instance.reviewer, name='Helpful Reviewer', language='All')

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
