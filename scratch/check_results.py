import os
import sys
import django
from django.utils import timezone
import datetime
import json

# Add project root to path
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'devforge.settings')
django.setup()

from logs.models import DevLog
from django.contrib.auth import get_user_model

User = get_user_model()
users = User.objects.all()

for user in users:
    logs = DevLog.objects.filter(user=user)
    print(f"User: {user.username}, Logs: {logs.count()}")
    for log in logs:
        print(f"  - {log.created_at.date()}: {log.hours}h ({log.content[:30]}...)")

print("\n--- Heatmap API Check ---")
from logs.views import heatmap_data_view
from django.test import RequestFactory
factory = RequestFactory()

for user in users:
    request = factory.get(f'/api/heatmap/{user.username}/')
    response = heatmap_data_view(request, user.username)
    data = json.loads(response.content)
    print(f"User: {user.username}, Heatmap Dates: {list(data.keys())}")
