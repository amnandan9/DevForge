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

class Badge(models.Model):
    user       = models.ForeignKey(User, on_delete=models.CASCADE, related_name='badges')
    name       = models.CharField(max_length=100)
    language   = models.CharField(max_length=50)
    awarded_at = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        unique_together = ('user', 'name')
