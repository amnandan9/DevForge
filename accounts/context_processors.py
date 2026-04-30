from accounts.models import Announcement
from projects.models import Project
from django.contrib.auth import get_user_model

User = get_user_model()

def global_sidebar_data(request):
    data = {
        'trending_projects': Project.objects.all().order_by('-trending_score')[:5],
        'top_users': User.objects.all().order_by('-reputation')[:5],
        'active_announcements': Announcement.objects.filter(is_active=True).order_by('-created_at')[:3],
    }
    return data
