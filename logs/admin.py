from django.contrib import admin
from .models import DevLog, Reaction

@admin.register(DevLog)
class DevLogAdmin(admin.ModelAdmin):
    list_display = ('user', 'mood', 'hours', 'created_at')
    list_filter = ('mood', 'created_at')
    search_fields = ('user__username', 'content', 'tags')

@admin.register(Reaction)
class ReactionAdmin(admin.ModelAdmin):
    list_display = ('user', 'log', 'reaction_type')
    list_filter = ('reaction_type',)

