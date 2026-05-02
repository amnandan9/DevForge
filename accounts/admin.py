from django.contrib import admin
from django.contrib.auth.admin import UserAdmin
from .models import User, Badge, Announcement, Notification, FAQ, SiteReview
from logs.admin import DevLogInline

@admin.register(FAQ)
class FAQAdmin(admin.ModelAdmin):
    list_display = ('question', 'order', 'created_at')
    list_editable = ('order',)

@admin.register(SiteReview)
class SiteReviewAdmin(admin.ModelAdmin):
    list_display = ('user', 'upvotes', 'created_at')
    list_filter = ('created_at',)

@admin.register(User)
class CustomUserAdmin(UserAdmin):
    list_display = ('username', 'email', 'reputation', 'current_streak', 'is_staff')
    fieldsets = UserAdmin.fieldsets + (
        ('DevForge Info', {'fields': ('reputation', 'current_streak', 'longest_streak', 'avatar', 'bio', 'github_url')}),
    )
    inlines = [DevLogInline]

@admin.register(Badge)
class BadgeAdmin(admin.ModelAdmin):
    list_display = ('user', 'name', 'language', 'awarded_at')
    list_filter = ('language', 'name')
    search_fields = ('user__username', 'name')

@admin.register(Announcement)
class AnnouncementAdmin(admin.ModelAdmin):
    list_display = ('title', 'announcement_type', 'is_active', 'created_at', 'expires_at')
    list_filter = ('announcement_type', 'is_active')
    search_fields = ('title', 'body')

@admin.register(Notification)
class NotificationAdmin(admin.ModelAdmin):
    list_display = ('recipient', 'actor', 'verb', 'is_read', 'created_at')
    list_filter = ('is_read', 'created_at')
    search_fields = ('recipient__username', 'actor__username', 'verb')

