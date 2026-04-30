from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth import login
from django.contrib.auth.decorators import login_required
from .forms import CustomUserCreationForm
from .models import User, Notification
from snippets.models import Snippet
from reviews.models import Review
from projects.models import Project
from django.db.models import Avg
from django.contrib import messages
import json

def signup_view(request):
    if request.method == 'POST':
        form = CustomUserCreationForm(request.POST)
        if form.is_valid():
            user = form.save()
            login(request, user)
            return redirect('/')
    else:
        form = CustomUserCreationForm()
    return render(request, 'accounts/signup.html', {'form': form})

def profile_view(request, username):
    user_profile = get_object_or_404(User, username=username)
    
    # Top items
    top_snippet = Snippet.objects.filter(user=user_profile).annotate(avg_rating=Avg('ratings__stars')).order_by('-avg_rating', '-created_at').first()
    top_review = Review.objects.filter(reviewer=user_profile).order_by('-vote_score', '-created_at').first()
    top_project = Project.objects.filter(owner=user_profile).order_by('-trending_score', '-created_at').first()
    
    # Mood data for Chart.js
    from django.db.models import Count
    mood_list = list(user_profile.logs.values('mood').annotate(count=Count('mood')))
    mood_data = json.dumps(mood_list)
    
    return render(request, 'accounts/profile.html', {
        'user_profile': user_profile,
        'top_snippet': top_snippet,
        'top_review': top_review,
        'top_project': top_project,
        'mood_data': mood_data
    })

@login_required
def notifications_view(request):
    notifications = request.user.notifications.all()[:50]
    return render(request, 'accounts/notifications.html', {'notifications': notifications})

@login_required
def mark_notifications_read(request):
    request.user.notifications.filter(is_read=False).update(is_read=True)
    return redirect('notifications')

@login_required
def settings_view(request):
    if request.method == 'POST':
        # Simple update for now
        request.user.bio = request.POST.get('bio', '')
        request.user.github_url = request.POST.get('github_url', '')
        if 'avatar' in request.FILES:
            request.user.avatar = request.FILES['avatar']
        request.user.save()
        messages.success(request, "Profile updated successfully.")
        return redirect('settings')
    return render(request, 'accounts/settings.html')

def help_view(request):
    from .models import FAQ, SiteReview
    faqs = FAQ.objects.all()
    top_reviews = SiteReview.objects.all()[:5]
    return render(request, 'accounts/help.html', {
        'faqs': faqs,
        'top_reviews': top_reviews
    })

@login_required
def submit_site_review_view(request):
    from .models import SiteReview
    if request.method == 'POST':
        content = request.POST.get('content')
        if content:
            SiteReview.objects.create(user=request.user, content=content)
            messages.success(request, "Thank you for your review!")
    return redirect('profile', username=request.user.username)

@login_required
def admin_adjust_heatmap(request, username):
    if not request.user.is_superuser:
        messages.error(request, "Only superusers can adjust activity.")
        return redirect('profile', username=username)
    
    user_to_adjust = get_object_or_404(User, username=username)
    if request.method == 'POST':
        from logs.models import DevLog
        content = request.POST.get('content', 'Admin Adjustment')
        mood = request.POST.get('mood', 'activity')
        hours = request.POST.get('hours', 1.0)
        date_str = request.POST.get('date')
        
        log = DevLog.objects.create(
            user=user_to_adjust,
            content=content,
            mood=mood,
            hours=hours,
            tags='admin,adjustment'
        )
        if date_str:
            from django.utils.dateparse import parse_date
            parsed_date = parse_date(date_str)
            if parsed_date:
                # We need to set the time as well to avoid being stuck at midnight
                from django.utils import timezone
                import datetime
                naive_datetime = datetime.datetime.combine(parsed_date, datetime.time(12, 0))
                log.created_at = timezone.make_aware(naive_datetime)
                log.save()
        messages.success(request, f"Added activity for {username}")
        
        if 'admin-dash' in request.META.get('HTTP_REFERER', ''):
            return redirect('admin_dashboard')
        return redirect('profile', username=username)

@login_required
def terminal_view(request):
    return render(request, 'accounts/terminal.html')

@login_required
def terminal_command_api(request):
    import os
    if request.method == 'POST':
        try:
            data = json.loads(request.body)
            command = data.get('command', '').strip().lower()
        except:
            return JsonResponse({'output': 'Error parsing command'}, status=400)

        output = ""
        if command == 'help':
            output = "Available commands: help, whoami, reputation, ls, clear, date, projects, snippets"
        elif command == 'whoami':
            output = request.user.username
        elif command == 'reputation':
            output = f"Current Reputation: {request.user.reputation}"
        elif command == 'ls':
            output = "accounts/  logs/  projects/  reviews/  snippets/  manage.py  requirements.txt"
        elif command == 'date':
            output = timezone.now().strftime('%Y-%m-%d %H:%M:%S')
        elif command == 'projects':
            projects = Project.objects.filter(owner=request.user)
            output = "\n".join([f"- {p.title} ({p.stage})" for p in projects]) or "No projects found."
        elif command == 'snippets':
            snippets = Snippet.objects.filter(user=request.user)
            output = "\n".join([f"- {s.title} ({s.language})" for s in snippets]) or "No snippets found."
        elif command == '':
            output = ""
        else:
            output = f"Command not found: {command}. Type 'help' for available commands."

        return JsonResponse({'output': output, 'prompt': f"{request.user.username}@devforge:~$ "})
    return JsonResponse({'error': 'Method not allowed'}, status=405)

@login_required
def superuser_dashboard(request):
    if not request.user.is_superuser:
        messages.error(request, "Access denied.")
        return redirect('/')
    
    users = User.objects.all().order_by('-date_joined')
    return render(request, 'accounts/admin_dashboard.html', {'all_users': users})
