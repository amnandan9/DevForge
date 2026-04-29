from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from .models import Snippet, SnippetVersion
from .forms import SnippetForm
from django.db.models import Avg

def vault_grid_view(request):
    snippets = Snippet.objects.annotate(avg_rating=Avg('ratings__stars')).order_by('-created_at')
    return render(request, 'snippets/grid.html', {'snippets': snippets})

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
