from django.db import models
from django.conf import settings

class Snippet(models.Model):
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='snippets')
    title = models.CharField(max_length=200)
    code = models.TextField()
    language = models.CharField(max_length=50)
    description = models.TextField(blank=True)
    tags = models.CharField(max_length=200, blank=True)
    quality_score = models.IntegerField(default=0)
    forked_from = models.ForeignKey('self', null=True, blank=True, on_delete=models.SET_NULL, related_name='forks')
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    @property
    def line_count(self):
        return len(self.code.splitlines()) if self.code else 0

    def __str__(self):
        return self.title

class SnippetVersion(models.Model):
    snippet = models.ForeignKey(Snippet, on_delete=models.CASCADE, related_name='versions')
    code = models.TextField()
    version_number = models.IntegerField()
    change_note = models.CharField(max_length=200)
    created_at = models.DateTimeField(auto_now_add=True)

class SnippetRating(models.Model):
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE)
    snippet = models.ForeignKey(Snippet, on_delete=models.CASCADE, related_name='ratings')
    stars = models.IntegerField(choices=[(i, i) for i in range(1, 6)])
    
    class Meta:
        unique_together = ('user', 'snippet')

class Bookmark(models.Model):
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE)
    snippet = models.ForeignKey(Snippet, on_delete=models.CASCADE, related_name='bookmarks')
    saved_at = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        unique_together = ('user', 'snippet')

class SnippetReaction(models.Model):
    REACTION_TYPES = [('heart', '❤️'), ('unicorn', '🦄'), ('clap', '🙌'), ('idea', '💡')]
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE)
    snippet = models.ForeignKey(Snippet, on_delete=models.CASCADE, related_name='reactions')
    reaction_type = models.CharField(max_length=20, choices=REACTION_TYPES)
    
    class Meta:
        unique_together = ('user', 'snippet', 'reaction_type')
