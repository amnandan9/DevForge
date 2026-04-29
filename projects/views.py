from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.http import JsonResponse
from .models import Project, ProjectVote, CollabRequest
from .forms import ProjectForm, CollabRequestForm

@login_required
def project_vote_api(request, pk):
    if request.method == 'POST':
        project = get_object_or_404(Project, pk=pk)
        vote, created = ProjectVote.objects.get_or_create(user=request.user, project=project)
        if created:
            project.vote_count += 1
            project.save(update_fields=['vote_count'])
            project.compute_trending()
            
            # Reputation: +1 for receiving an upvote
            project.owner.reputation += 1
            project.owner.save(update_fields=['reputation'])
            
            return JsonResponse({'status': 'voted', 'count': project.vote_count})
        return JsonResponse({'status': 'already_voted', 'count': project.vote_count})
    return JsonResponse({'error': 'Invalid request'}, status=400)

def board_view(request):
    projects = Project.objects.all().order_by('-trending_score')
    return render(request, 'projects/board.html', {'projects': projects, 'tab': 'all'})

def collab_board_view(request):
    projects = Project.objects.filter(looking_for_collab=True).order_by('-created_at')
    return render(request, 'projects/board.html', {'projects': projects, 'tab': 'collab'})

@login_required
def new_project_view(request):
    if request.method == 'POST':
        form = ProjectForm(request.POST, request.FILES)
        if form.is_valid():
            project = form.save(commit=False)
            project.owner = request.user
            project.save()
            return redirect('project_detail', pk=project.pk)
    else:
        form = ProjectForm()
    return render(request, 'projects/new.html', {'form': form})

def project_detail_view(request, pk):
    project = get_object_or_404(Project, pk=pk)
    project.view_count += 1
    project.save(update_fields=['view_count'])
    project.compute_trending()
    
    if request.method == 'POST' and 'collab_submit' in request.POST and request.user.is_authenticated:
        form = CollabRequestForm(request.POST)
        if form.is_valid():
            req = form.save(commit=False)
            req.sender = request.user
            req.project = project
            req.save()
            return redirect('project_detail', pk=pk)
    else:
        form = CollabRequestForm()
        
    return render(request, 'projects/detail.html', {'project': project, 'form': form})

@login_required
def collab_inbox_view(request):
    requests = CollabRequest.objects.filter(project__owner=request.user).order_by('-sent_at')
    return render(request, 'projects/inbox.html', {'requests': requests})
