from django.shortcuts import render, redirect, get_object_or_404
import json
from django.contrib.auth.decorators import login_required
from .models import Snippet, SnippetVersion, SnippetRating, SnippetReaction
from .forms import SnippetForm
from django.db.models import Avg
from django.http import JsonResponse

@login_required
def snippet_reaction_api(request, pk):
    if request.method == 'POST':
        snippet = get_object_or_404(Snippet, pk=pk)
        try:
            data = json.loads(request.body)
            r_type = data.get('type', 'heart')
        except:
            r_type = 'heart'
            
        reaction_qs = SnippetReaction.objects.filter(user=request.user, snippet=snippet, reaction_type=r_type)
        if reaction_qs.exists():
            reaction_qs.delete()
            status = 'removed'
        else:
            SnippetReaction.objects.create(user=request.user, snippet=snippet, reaction_type=r_type)
            status = 'added'
            
        count = snippet.reactions.filter(reaction_type=r_type).count()
        return JsonResponse({'status': status, 'type': r_type, 'count': count})
    return JsonResponse({'error': 'Invalid request'}, status=400)

@login_required
def snippet_rate_api(request, pk):
    if request.method == 'POST':
        snippet = get_object_or_404(Snippet, pk=pk)
        try:
            data = json.loads(request.body)
            stars = int(data.get('stars', 5))
        except:
            stars = 5
            
        rating, created = SnippetRating.objects.update_or_create(
            user=request.user, snippet=snippet, 
            defaults={'stars': stars}
        )
        
        # Update reputation for the author
        if created:
            snippet.user.reputation += 2
            snippet.user.save(update_fields=['reputation'])

        avg_rating = snippet.ratings.aggregate(Avg('stars'))['stars__avg'] or 0
        return JsonResponse({'status': 'rated', 'avg': round(avg_rating, 1)})
    return JsonResponse({'error': 'Invalid request'}, status=400)

from django.db.models import Avg, Count

def vault_grid_view(request):
    query = request.GET.get('q', '')
    snippets = Snippet.objects.annotate(
        avg_rating=Avg('ratings__stars'),
        reaction_count=Count('reactions')
    )
    
    if query:
        from django.db.models import Q
        snippets = snippets.filter(
            Q(title__icontains=query) | 
            Q(tags__icontains=query) | 
            Q(description__icontains=query)
        )
        
    snippets = snippets.order_by('-created_at')
    return render(request, 'snippets/grid.html', {'snippets': snippets, 'query': query})

@login_required
def new_snippet_view(request):
    if request.method == 'POST':
        form = SnippetForm(request.POST)
        if form.is_valid():
            snippet = form.save(commit=False)
            snippet.user = request.user
            # Quality score logic
            snippet.quality_score = min(100, len(snippet.code) // 10 + len(snippet.description) // 5)
            snippet.save()
            return redirect('snippet_detail', pk=snippet.pk)
    else:
        form = SnippetForm()
    return render(request, 'snippets/new.html', {'form': form})

def snippet_detail_view(request, pk):
    snippet = get_object_or_404(Snippet, pk=pk)
    versions = snippet.versions.all().order_by('-version_number')
    avg_rating = snippet.ratings.aggregate(Avg('stars'))['stars__avg'] or 0
    return render(request, 'snippets/detail.html', {
        'snippet': snippet,
        'versions': versions,
        'avg_rating': round(avg_rating, 1)
    })

@login_required
def fork_snippet_view(request, pk):
    original = get_object_or_404(Snippet, pk=pk)
    if request.method == 'POST':
        form = SnippetForm(request.POST)
        if form.is_valid():
            fork = form.save(commit=False)
            fork.user = request.user
            fork.forked_from = original
            fork.save()
            return redirect('snippet_detail', pk=fork.pk)
    else:
        form = SnippetForm(initial={
            'title': f"Fork of {original.title}",
            'code': original.code,
            'language': original.language,
            'description': original.description,
            'tags': original.tags
        })
    return render(request, 'snippets/fork.html', {'form': form, 'original': original})
