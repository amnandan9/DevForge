from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.http import JsonResponse
from .models import Project, ProjectVote, CollabRequest, ProjectReaction
from .forms import ProjectForm, CollabRequestForm

@login_required
def project_vote_api(request, pk):
    if request.method == 'POST':
        import json
        project = get_object_or_404(Project, pk=pk)
        try:
            data = json.loads(request.body)
            v_type = int(data.get('vote_type', 1)) # 1 for up, -1 for down
        except:
            v_type = 1
            
        vote_qs = ProjectVote.objects.filter(user=request.user, project=project)
        
        if vote_qs.exists():
            existing_vote = vote_qs.first()
            if existing_vote.vote_type == v_type:
                # Remove vote if same type clicked again
                project.vote_count -= v_type
                project.owner.reputation -= v_type
                existing_vote.delete()
                status = 'removed'
            else:
                # Change vote type
                old_type = existing_vote.vote_type
                project.vote_count -= old_type # undo old
                project.vote_count += v_type   # add new
                project.owner.reputation += (v_type - old_type)
                existing_vote.vote_type = v_type
                existing_vote.save()
                status = 'changed'
        else:
            # New vote
            ProjectVote.objects.create(user=request.user, project=project, vote_type=v_type)
            project.vote_count += v_type
            project.owner.reputation += v_type
            status = 'added'
            
        project.save(update_fields=['vote_count'])
        project.owner.save(update_fields=['reputation'])
        project.compute_trending()
        return JsonResponse({'status': status, 'count': project.vote_count, 'vote_type': v_type})
    return JsonResponse({'error': 'Invalid request'}, status=400)

@login_required
def project_reaction_api(request, pk):
    if request.method == 'POST':
        project = get_object_or_404(Project, pk=pk)
        try:
            data = json.loads(request.body)
            r_type = data.get('type', 'heart')
        except:
            r_type = 'heart'
            
        reaction_qs = ProjectReaction.objects.filter(user=request.user, project=project, reaction_type=r_type)
        if reaction_qs.exists():
            reaction_qs.delete()
            status = 'removed'
        else:
            ProjectReaction.objects.create(user=request.user, project=project, reaction_type=r_type)
            status = 'added'
            
        count = project.reactions.filter(reaction_type=r_type).count()
        return JsonResponse({'status': status, 'type': r_type, 'count': count})
    return JsonResponse({'error': 'Invalid request'}, status=400)

from django.db.models import Count

def board_view(request):
    query = request.GET.get('q', '')
    projects = Project.objects.annotate(reaction_count=Count('reactions'))
    
    if query:
        from django.db.models import Q
        projects = projects.filter(
            Q(title__icontains=query) | 
            Q(tech_stack__icontains=query) | 
            Q(description__icontains=query)
        )
        
    projects = projects.order_by('-trending_score')
    return render(request, 'projects/board.html', {'projects': projects, 'tab': 'all', 'query': query})

def collab_board_view(request):
    projects = Project.objects.filter(looking_for_collab=True).annotate(reaction_count=Count('reactions')).order_by('-created_at')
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

from accounts.models import Notification
import json

@login_required
def respond_collab_api(request, pk):
    if request.method == 'POST':
        collab_req = get_object_or_404(CollabRequest, pk=pk)
        if collab_req.project.owner != request.user:
            return JsonResponse({'error': 'Unauthorized'}, status=403)
            
        try:
            data = json.loads(request.body)
            new_status = data.get('status')
        except:
            return JsonResponse({'error': 'Invalid data'}, status=400)
            
        if new_status not in ['accepted', 'declined']:
            return JsonResponse({'error': 'Invalid status'}, status=400)
            
        collab_req.status = new_status
        collab_req.save()
        
        # Notify sender
        Notification.objects.create(
            recipient=collab_req.sender,
            actor=request.user,
            verb=f"{new_status} your collaboration request for '{collab_req.project.title}'",
            target_url=f"/board/{collab_req.project.pk}/"
        )
        
        return JsonResponse({'status': 'success'})
    return JsonResponse({'error': 'Invalid request'}, status=400)

@login_required
def collab_inbox_view(request):
    requests = CollabRequest.objects.filter(project__owner=request.user).order_by('-sent_at')
    return render(request, 'projects/inbox.html', {'requests': requests})
