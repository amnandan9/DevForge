from django.db import models
from django.conf import settings
from django.utils import timezone

class DevLog(models.Model):
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='logs')
    content = models.TextField()
    mood = models.CharField(max_length=50, choices=[('focused', 'Focused'), ('frustrated', 'Frustrated'), ('flow', 'Flow State'), ('learning', 'Learning'), ('activity', 'Activity Update')])
    hours = models.DecimalField(max_digits=4, decimal_places=1)
    quality_score = models.IntegerField(default=0)
    tags = models.CharField(max_length=200, help_text="Comma separated tags")
    target_url = models.CharField(max_length=255, blank=True, null=True)
    created_at = models.DateTimeField(default=timezone.now)
    
    def __str__(self):
        return f"{self.user.username} - {self.created_at.date()}"
    
    @property
    def reacted_users(self):
        return [r.user for r in self.reactions.all()]

class Reaction(models.Model):
    REACTION_TYPES = [
        ('heart', '❤️'),
        ('unicorn', '🦄'),
        ('clap', '🙌'),
        ('idea', '💡')
    ]
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE)
    log = models.ForeignKey(DevLog, on_delete=models.CASCADE, related_name='reactions')
    reaction_type = models.CharField(max_length=20, choices=REACTION_TYPES)
    
    class Meta:
        unique_together = ('user', 'log', 'reaction_type')
