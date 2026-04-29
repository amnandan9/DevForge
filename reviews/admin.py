from django.contrib import admin
from .models import Submission, Review, Vote

@admin.register(Submission)
class SubmissionAdmin(admin.ModelAdmin):
    list_display = ('title', 'submitter', 'language', 'status', 'bounty_points', 'created_at')
    list_filter = ('status', 'language', 'created_at')
    search_fields = ('title', 'submitter__username', 'code')

@admin.register(Review)
class ReviewAdmin(admin.ModelAdmin):
    list_display = ('submission', 'reviewer', 'is_approved', 'vote_score', 'created_at')
    list_filter = ('is_approved', 'created_at')
    search_fields = ('submission__title', 'reviewer__username', 'feedback')

@admin.register(Vote)
class VoteAdmin(admin.ModelAdmin):
    list_display = ('user', 'review', 'is_upvote')

