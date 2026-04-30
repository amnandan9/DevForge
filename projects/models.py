from django.db import models
from django.conf import settings
from django.utils import timezone

class Project(models.Model):
    STAGE_CHOICES = [
        ('idea', 'Just an idea'),
        ('prototype', 'Prototype'),
        ('completed', 'Completed')
    ]
    owner = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='projects')
    title = models.CharField(max_length=200)
    description = models.TextField()
    thumbnail = models.ImageField(upload_to='project_thumbnails/', blank=True, null=True)
    stage = models.CharField(max_length=20, choices=STAGE_CHOICES, default='prototype')
    visibility = models.CharField(max_length=20, choices=[('public', 'Public'), ('private', 'Private')], default='public')
    demo_link = models.URLField(blank=True)
    repo_link = models.URLField(blank=True)
    tags = models.CharField(max_length=200, help_text="Comma separated tags")
    looking_for_collab = models.BooleanField(default=False)
    collab_bounty = models.IntegerField(default=0) # Bounty offered for successful collab
    vote_count = models.IntegerField(default=0) # Sum of upvotes - downvotes
    score = models.IntegerField(default=0)      # Redundant but useful
    view_count = models.IntegerField(default=0)
    trending_score = models.FloatField(default=0.0)
    created_at = models.DateTimeField(auto_now_add=True)
    
    def compute_trending(self):
        age_hours = (timezone.now() - self.created_at).total_seconds() / 3600
        self.trending_score = (self.vote_count * 3 + self.view_count) / ((age_hours + 2) ** 1.5)
        self.save(update_fields=['trending_score'])
        
    def __str__(self):
        return self.title

class ProjectVote(models.Model):
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE)
    project = models.ForeignKey(Project, on_delete=models.CASCADE, related_name='votes')
    vote_type = models.SmallIntegerField(choices=[(1, 'Upvote'), (-1, 'Downvote')], default=1)
    
    class Meta:
        unique_together = ('user', 'project')

class CollabRequest(models.Model):
    STATUS = [('pending','Pending'),('accepted','Accepted'),('declined','Declined')]
    sender = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='sent_requests')
    project = models.ForeignKey(Project, on_delete=models.CASCADE, related_name='collab_requests')
    message = models.TextField()
    status = models.CharField(max_length=20, choices=STATUS, default='pending')
    bounty_offered = models.IntegerField(default=0) # Specific bounty for this contributor
    sent_at = models.DateTimeField(auto_now_add=True)

class ProjectReaction(models.Model):
    REACTION_TYPES = [('heart', '❤️'), ('unicorn', '🦄'), ('clap', '🙌'), ('idea', '💡')]
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE)
    project = models.ForeignKey(Project, on_delete=models.CASCADE, related_name='reactions')
    reaction_type = models.CharField(max_length=20, choices=REACTION_TYPES)
    
    class Meta:
        unique_together = ('user', 'project', 'reaction_type')
