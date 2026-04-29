from projects.models import Project
from accounts.models import User, Announcement

def global_sidebar_data(request):
    return {
        'trending_projects': Project.objects.order_by('-trending_score', '-created_at')[:3],
        'top_users': User.objects.order_by('-reputation')[:5],
        'active_announcements': Announcement.objects.filter(is_active=True).order_by('-created_at')[:1],
    }
