from django.contrib import admin
from .models import DevLog, Reaction

class DevLogInline(admin.TabularInline):
    model = DevLog
    extra = 1
    fields = ('created_at', 'hours', 'mood', 'content', 'tags')
    ordering = ('-created_at',)

@admin.register(DevLog)
class DevLogAdmin(admin.ModelAdmin):
    list_display = ('user', 'mood', 'hours', 'created_at')
    list_filter = ('mood', 'created_at', 'user')
    search_fields = ('user__username', 'content', 'tags')
    fields = ('user', 'created_at', 'hours', 'mood', 'content', 'tags', 'quality_score', 'target_url')
    date_hierarchy = 'created_at'

@admin.register(Reaction)
class ReactionAdmin(admin.ModelAdmin):
    list_display = ('user', 'log', 'reaction_type')
    list_filter = ('reaction_type',)

