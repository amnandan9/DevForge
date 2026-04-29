from django.contrib import admin
from .models import Snippet, SnippetVersion, SnippetRating, Bookmark

@admin.register(Snippet)
class SnippetAdmin(admin.ModelAdmin):
    list_display = ('title', 'user', 'language', 'quality_score', 'created_at')
    list_filter = ('language', 'created_at')
    search_fields = ('title', 'user__username', 'code', 'tags')

@admin.register(SnippetVersion)
class SnippetVersionAdmin(admin.ModelAdmin):
    list_display = ('snippet', 'version_number', 'created_at')

@admin.register(SnippetRating)
class SnippetRatingAdmin(admin.ModelAdmin):
    list_display = ('snippet', 'user', 'stars')

@admin.register(Bookmark)
class BookmarkAdmin(admin.ModelAdmin):
    list_display = ('snippet', 'user', 'saved_at')

