import os
import django

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'devforge.settings')
django.setup()

from django.contrib.sites.models import Site
from allauth.socialaccount.models import SocialApp

def setup_social_app():
    # Ensure site exists
    site, created = Site.objects.get_or_create(id=1, defaults={'domain': '127.0.0.1:8000', 'name': 'DevForge'})
    
    # Create Google SocialApp if it doesn't exist
    app, created = SocialApp.objects.get_or_create(
        provider='google',
        defaults={
            'name': 'Google Login',
            'client_id': 'placeholder-client-id',
            'secret': 'placeholder-secret',
        }
    )
    
    if created or not app.sites.filter(id=site.id).exists():
        app.sites.add(site)
        print(f"SocialApp 'google' linked to site {site.id}")
    else:
        print("SocialApp 'google' already exists and is linked.")

if __name__ == "__main__":
    setup_social_app()
