from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.http import JsonResponse
from .models import Submission, Review, Vote
from .forms import SubmissionForm, ReviewForm
from django.db.models import Sum
from django.utils import timezone
from datetime import timedelta
import json

@login_required
def review_vote_api(request, pk):
    if request.method == 'POST':
        review = get_object_or_404(Review, pk=pk)
        try:
            data = json.loads(request.body)
            is_upvote = data.get('is_upvote', True)
        except:
            is_upvote = True
            
        vote, created = Vote.objects.get_or_create(user=request.user, review=review, defaults={'is_upvote': is_upvote})
        
        if not created:
            # If changing vote
            if vote.is_upvote != is_upvote:
                vote.is_upvote = is_upvote
                vote.save()
                return JsonResponse({'status': 'voted', 'score': review.vote_score})
            return JsonResponse({'status': 'already_voted', 'score': review.vote_score})
        
        return JsonResponse({'status': 'voted', 'score': review.vote_score})
    return JsonResponse({'error': 'Invalid request'}, status=400)

def submission_list_view(request):
    submissions = Submission.objects.all().order_by('-created_at')
    return render(request, 'reviews/list.html', {'submissions': submissions})

@login_required
def new_submission_view(request):
    if request.method == 'POST':
        form = SubmissionForm(request.POST)
        if form.is_valid():
            sub = form.save(commit=False)
            sub.submitter = request.user
            # Deduct bounty points
            if sub.bounty_points > request.user.reputation:
                form.add_error('bounty_points', 'Not enough reputation points')
            else:
                request.user.reputation -= sub.bounty_points
                request.user.save()
                sub.save()
                return redirect('submission_detail', pk=sub.pk)
    else:
        form = SubmissionForm()
    return render(request, 'reviews/new.html', {'form': form})

@login_required
def submission_detail_view(request, pk):
    submission = get_object_or_404(Submission, pk=pk)
    reviews = submission.reviews.all().order_by('-vote_score', '-created_at')
    
    if request.method == 'POST' and 'review_submit' in request.POST:
        form = ReviewForm(request.POST)
        if form.is_valid():
            review = form.save(commit=False)
            review.submission = submission
            review.reviewer = request.user
            review.save()
            return redirect('submission_detail', pk=pk)
    else:
        form = ReviewForm()
        
    return render(request, 'reviews/detail.html', {
        'submission': submission,
        'reviews': reviews,
        'form': form
    })

def leaderboard_view(request):
    week_ago = timezone.now() - timedelta(days=7)
    top = (Review.objects
           .filter(created_at__gte=week_ago)
           .values('reviewer__username', 'reviewer__id')
           .annotate(weekly_pts=Sum('vote_score'))
           .order_by('-weekly_pts')[:10])
    return render(request, 'reviews/leaderboard.html', {'top': top})
