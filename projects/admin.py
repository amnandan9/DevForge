from django.contrib import admin
from .models import Project, ProjectVote, CollabRequest

@admin.register(Project)
class ProjectAdmin(admin.ModelAdmin):
    list_display = ('title', 'owner', 'stage', 'vote_count', 'trending_score', 'created_at')
    list_filter = ('stage', 'looking_for_collab', 'created_at')
    search_fields = ('title', 'owner__username', 'description', 'tags')

@admin.register(ProjectVote)
class ProjectVoteAdmin(admin.ModelAdmin):
    list_display = ('user', 'project')

@admin.register(CollabRequest)
class CollabRequestAdmin(admin.ModelAdmin):
    list_display = ('sender', 'project', 'status', 'sent_at')
    list_filter = ('status', 'sent_at')

