from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.http import JsonResponse
from .models import DevLog, Reaction
from .forms import DevLogForm
import json
from django.http import JsonResponse

@login_required
def reaction_api(request, pk):
    if request.method == 'POST':
        log = get_object_or_404(DevLog, pk=pk)
        try:
            data = json.loads(request.body)
            r_type = data.get('type', 'heart')
        except:
            r_type = 'heart'
            
        reaction_qs = Reaction.objects.filter(user=request.user, log=log, reaction_type=r_type)
        if reaction_qs.exists():
            reaction_qs.delete()
            status = 'removed'
        else:
            Reaction.objects.create(user=request.user, log=log, reaction_type=r_type)
            status = 'added'
            
        count = log.reactions.filter(reaction_type=r_type).count()
        return JsonResponse({'status': status, 'type': r_type, 'count': count})
    return JsonResponse({'error': 'Invalid request'}, status=400)
from snippets.models import Snippet
from projects.models import Project
from django.utils import timezone
from datetime import timedelta
from django.db.models import Sum, Avg

def home_view(request):
    recent_logs = DevLog.objects.select_related('user').order_by('-created_at')[:5]
    top_snippets = Snippet.objects.annotate(avg_rating=Avg('ratings__stars')).order_by('-avg_rating', '-created_at')[:5]
    trending_projects = Project.objects.order_by('-trending_score', '-created_at')[:5]
    total_logs = DevLog.objects.count()
    
    return render(request, 'home.html', {
        'recent_logs': recent_logs,
        'top_snippets': top_snippets,
        'trending_projects': trending_projects,
        'total_logs': total_logs
    })

def feed_view(request):
    query = request.GET.get('q', '')
    logs = DevLog.objects.select_related('user')
    
    if query:
        from django.db.models import Q
        logs = logs.filter(
            Q(content__icontains=query) | 
            Q(tags__icontains=query) | 
            Q(user__username__icontains=query)
        )
        
    logs = logs.order_by('-created_at')
    return render(request, 'logs/feed.html', {'logs': logs, 'query': query})


@login_required
def new_log_view(request):
    if request.method == 'POST':
        form = DevLogForm(request.POST)
        if form.is_valid():
            log = form.save(commit=False)
            log.user = request.user
            
            # Only superusers can set custom dates
            if request.user.is_superuser and form.cleaned_data.get('created_at'):
                custom_date = form.cleaned_data.get('created_at')
                # Combine date with current time to maintain granularity
                now = timezone.now()
                log.created_at = timezone.make_aware(
                    timezone.datetime.combine(custom_date, now.time())
                )
            
            # Simple quality score calc
            score = min(100, len(log.content) // 5 + len(log.tags.split(',')) * 5)
            log.quality_score = score
            log.save()
            return redirect('feed')
    else:
        form = DevLogForm()
    return render(request, 'logs/new.html', {'form': form})

def weekly_digest_view(request, username):
    week_ago = timezone.now() - timedelta(days=7)
    logs = DevLog.objects.filter(user__username=username, created_at__gte=week_ago)
    total_hours = logs.aggregate(Sum('hours'))['hours__sum'] or 0
    return render(request, 'logs/digest.html', {
        'logs': logs,
        'profile_username': username,
        'total_hours': total_hours
    })

def heatmap_data_view(request, username):
    year_ago = timezone.now() - timedelta(days=365)
    logs = DevLog.objects.filter(user__username=username, created_at__gte=year_ago).values('created_at__date', 'hours', 'content')
    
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
        
    return JsonResponse(data)
