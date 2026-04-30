import os
import django
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'devforge.settings')
django.setup()
from logs.models import DevLog
for l in DevLog.objects.all():
    print(f"User: {l.user.username} | Date: {l.created_at} | Hours: {l.hours} | Content: {l.content}")
