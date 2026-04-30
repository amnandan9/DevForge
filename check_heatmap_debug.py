import os
import django
import json
from django.utils import timezone
from datetime import timedelta

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'devforge.settings')
django.setup()

from accounts.models import User
from logs.models import DevLog

def check_heatmap_data(username):
    user = User.objects.get(username=username)
    year_ago = timezone.now() - timedelta(days=365)
    logs = DevLog.objects.filter(user=user, created_at__gte=year_ago).values('created_at__date', 'hours', 'content')
    
    data = {}
    for log in logs:
        date_str = log['created_at__date'].strftime('%Y-%m-%d')
        if date_str not in data:
            data[date_str] = {'hours': 0, 'reasons': []}
        
        hours_val = log['hours']
        if hours_val is not None:
            data[date_str]['hours'] += float(hours_val)
        if log['content']:
            data[date_str]['reasons'].append(log['content'])
    
    print(json.dumps(data, indent=2))

if __name__ == "__main__":
    # Check for first user
    user = User.objects.first()
    if user:
        print(f"Checking data for user: {user.username}")
        check_heatmap_data(user.username)
    else:
        print("No users found.")
