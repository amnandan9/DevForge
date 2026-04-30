from django.contrib.auth.models import AbstractUser
from django.db import models

class User(AbstractUser):
    reputation     = models.IntegerField(default=0)
    current_streak = models.IntegerField(default=0)
    longest_streak = models.IntegerField(default=0)
    last_log_date  = models.DateField(null=True, blank=True)
    avatar         = models.ImageField(upload_to='avatars/', blank=True)
    bio            = models.TextField(blank=True)
    github_url     = models.URLField(blank=True)
    
    @property
    def unread_notifications_count(self):
        return self.notifications.filter(is_read=False).count()

    @property
    def unread_messages_count(self):
        from messaging.models import Message
        return Message.objects.filter(recipient=self, is_read=False).count()

class Badge(models.Model):
    user       = models.ForeignKey(User, on_delete=models.CASCADE, related_name='badges')
    name       = models.CharField(max_length=100)
    language   = models.CharField(max_length=50)
    awarded_at = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        unique_together = ('user', 'name')

class Announcement(models.Model):
    title = models.CharField(max_length=200)
    body = models.TextField()
    is_active = models.BooleanField(default=True)
    announcement_type = models.CharField(
        choices=[('info','Info'),('warning','Warning'),('success','Success')],
        max_length=20, default='info'
    )
    created_at = models.DateTimeField(auto_now_add=True)
    expires_at = models.DateTimeField(null=True, blank=True)

    def __str__(self):
        return self.title

class Notification(models.Model):
    recipient = models.ForeignKey(User, on_delete=models.CASCADE, related_name='notifications')
    actor = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True)
    verb = models.CharField(max_length=100)  # e.g., "upvoted your project"
    target_url = models.CharField(max_length=300, blank=True)
    is_read = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-created_at']

class FAQ(models.Model):
    question = models.CharField(max_length=255)
    answer = models.TextField()
    order = models.IntegerField(default=0)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['order', '-created_at']

class SiteReview(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='site_reviews')
    content = models.TextField()
    upvotes = models.IntegerField(default=0)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-upvotes', '-created_at']
    
class Suggestion(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='suggestions')
    title = models.CharField(max_length=200)
    content = models.TextField()
    upvotes = models.ManyToManyField(User, related_name='suggestion_votes', blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    @property
    def vote_count(self):
        return self.upvotes.count()

    class Meta:
        ordering = ['-created_at']

