from django.db import models
from django.conf import settings

class Submission(models.Model):
    TICKET_TYPES = [
        ('bug', 'Bug'),
        ('feature', 'Feature'),
        ('task', 'Task'),
        ('question', 'Question')
    ]
    PRIORITIES = [
        ('low', 'Low'),
        ('medium', 'Medium'),
        ('high', 'High'),
        ('urgent', 'Urgent')
    ]
    STATUS_CHOICES = [('open', 'Open'), ('in_progress', 'In Progress'), ('resolved', 'Resolved')]
    submitter = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='submissions')
    title = models.CharField(max_length=200)
    code = models.TextField(help_text="Single file content for review")
    language = models.CharField(max_length=50)
    ticket_type = models.CharField(max_length=20, choices=TICKET_TYPES, default='bug')
    priority = models.CharField(max_length=20, choices=PRIORITIES, default='medium')
    assignee = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True, blank=True, related_name='assigned_tickets')
    bounty_points = models.IntegerField(default=0)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='open')
    created_at = models.DateTimeField(auto_now_add=True)
    
    def __str__(self):
        return self.title

class Review(models.Model):
    submission = models.ForeignKey(Submission, on_delete=models.CASCADE, related_name='reviews')
    reviewer = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='given_reviews')
    feedback = models.TextField()
    suggested_code = models.TextField(blank=True)
    is_approved = models.BooleanField(default=False)
    vote_score = models.IntegerField(default=0)
    created_at = models.DateTimeField(auto_now_add=True)

class Vote(models.Model):
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE)
    review = models.ForeignKey(Review, on_delete=models.CASCADE, related_name='votes')
    is_upvote = models.BooleanField(default=True)
    
    class Meta:
        unique_together = ('user', 'review')

class SubmissionVote(models.Model):
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE)
    submission = models.ForeignKey(Submission, on_delete=models.CASCADE, related_name='votes')
    
    class Meta:
        unique_together = ('user', 'submission')
