from django.utils import timezone
from datetime import timedelta

def update_user_streak(user):
    today = timezone.now().date()
    
    if user.last_log_date == today:
        return
        
    if user.last_log_date == today - timedelta(days=1):
        user.current_streak += 1
    else:
        user.current_streak = 1
        
    user.longest_streak = max(user.longest_streak, user.current_streak)
    user.last_log_date = today
    user.save(update_fields=['current_streak', 'longest_streak', 'last_log_date'])
