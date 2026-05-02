import os
import django
import sys

# Add the current directory to sys.path
sys.path.append(os.getcwd())

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'devforge.settings')
django.setup()

from django.contrib.sites.models import Site
from allauth.socialaccount.models import SocialApp

def setup_social_app():
    try:
        # Ensure site exists
        # Use 127.0.0.1:6789 to match the current running port
        site, created = Site.objects.get_or_create(id=1, defaults={'domain': '127.0.0.1:6789', 'name': 'DevForge'})
        if not created and site.domain != '127.0.0.1:6789':
            site.domain = '127.0.0.1:6789'
            site.save()
        print(f"Site: {site}, Created: {created}")
        
        client_id = os.environ.get('GOOGLE_CLIENT_ID', 'placeholder-client-id')
        secret = os.environ.get('GOOGLE_CLIENT_SECRET', 'placeholder-secret')
        
        # Create or Update Google SocialApp
        app, created = SocialApp.objects.get_or_create(
            provider='google',
            defaults={
                'name': 'Google Login',
                'client_id': client_id,
                'secret': secret,
            }
        )
        
        if not created:
            app.client_id = client_id
            app.secret = secret
            app.save()
            print("Updated existing SocialApp with keys from .env")
        else:
            print(f"Created new SocialApp: {app}")
        
        if not app.sites.filter(id=site.id).exists():
            app.sites.add(site)
            print(f"SocialApp 'google' linked to site {site.id}")
        else:
            print("SocialApp 'google' already exists and is linked.")
            
        print("DATABASE_FIX_COMPLETE")
    except Exception as e:
        print(f"ERROR: {e}")

if __name__ == "__main__":
    setup_social_app()
