from django.db.models.signals import post_save
from django.dispatch import receiver
from logs.models import DevLog
from django.utils import timezone
from .models import User

@receiver(post_save, sender=DevLog)
def update_user_streak(sender, instance, created, **kwargs):
    if created:
        user = instance.user
        today = timezone.now().date()
        
        if user.last_log_date == today:
            return # Already logged today
            
        if user.last_log_date == today - timezone.timedelta(days=1):
            user.current_streak += 1
        else:
            user.current_streak = 1
            
        user.last_log_date = today
        if user.current_streak > user.longest_streak:
            user.longest_streak = user.current_streak
            
        # Also check for reputation badges
        if user.reputation >= 1000:
            from .models import Badge
            Badge.objects.get_or_create(user=user, name="1K Reputation Badge", language="General")

        user.save(update_fields=['current_streak', 'longest_streak', 'last_log_date', 'reputation'])
