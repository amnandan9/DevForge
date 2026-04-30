from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.http import JsonResponse
from .models import Submission, Review, Vote, SubmissionVote
from .forms import SubmissionForm, ReviewForm
from django.db.models import Sum
from django.utils import timezone
from datetime import timedelta
import json
from rest_framework import viewsets, permissions, status
from rest_framework.response import Response
from rest_framework.decorators import action
from .serializers import SubmissionSerializer, ReviewSerializer

@login_required
def review_vote_api(request, pk):
    if request.method == 'POST':
        review = get_object_or_404(Review, pk=pk)
        try:
            data = json.loads(request.body)
            is_upvote = data.get('is_upvote', True)
        except:
            is_upvote = True
            
        vote_qs = Vote.objects.filter(user=request.user, review=review)
        if vote_qs.exists():
            vote = vote_qs.first()
            if vote.is_upvote == is_upvote:
                # Toggle off
                vote.delete()
                score_change = -1 if is_upvote else 1
                review.vote_score += score_change
                review.save(update_fields=['vote_score'])
                return JsonResponse({'status': 'unvoted', 'score': review.vote_score})
            else:
                # Change vote
                vote.is_upvote = is_upvote
                vote.save()
                score_change = 2 if is_upvote else -2
                review.vote_score += score_change
                review.save(update_fields=['vote_score'])
                return JsonResponse({'status': 'voted', 'score': review.vote_score})
        else:
            # New vote
            Vote.objects.create(user=request.user, review=review, is_upvote=is_upvote)
            score_change = 1 if is_upvote else -1
            review.vote_score += score_change
            review.save(update_fields=['vote_score'])
            return JsonResponse({'status': 'voted', 'score': review.vote_score})
    return JsonResponse({'error': 'Invalid request'}, status=400)

@login_required
def submission_vote_api(request, pk):
    if request.method == 'POST':
        submission = get_object_or_404(Submission, pk=pk)
        vote_qs = SubmissionVote.objects.filter(user=request.user, submission=submission)
        if vote_qs.exists():
            vote_qs.delete()
            return JsonResponse({'status': 'unvoted', 'count': submission.votes.count()})
        else:
            SubmissionVote.objects.create(user=request.user, submission=submission)
            return JsonResponse({'status': 'voted', 'count': submission.votes.count()})
    return JsonResponse({'error': 'Invalid request'}, status=400)

from accounts.models import Notification

@login_required
def approve_review_view(request, pk):
    review = get_object_or_404(Review, pk=pk)
    submission = review.submission
    
    if submission.submitter != request.user:
        return redirect('submission_detail', pk=submission.pk)
        
    if submission.status == 'resolved':
        return redirect('submission_detail', pk=submission.pk)

    reviewer = review.reviewer
    reviewer.reputation += submission.bounty_points
    reviewer.save()
    
    review.is_approved = True
    review.save()
    
    submission.status = 'resolved'
    submission.save()
    
    Notification.objects.create(
        recipient=reviewer,
        actor=request.user,
        verb=f"approved your review for '{submission.title}' and awarded {submission.bounty_points} Rep",
        target_url=f"/review/{submission.pk}/"
    )

    from logs.models import DevLog
    DevLog.objects.create(
        user=reviewer,
        content=f"🏆 Review Approved: My feedback on '{submission.title}' was accepted! +{submission.bounty_points} Rep",
        mood='activity',
        hours=0,
        tags='review,achievement',
        target_url=f"/review/{submission.pk}/"
    )
    
    return redirect('submission_detail', pk=submission.pk)

def submission_list_view(request):
    if request.user.is_authenticated and request.user.is_superuser:
        submissions = Submission.objects.all().order_by('-created_at')
    else:
        submissions = Submission.objects.filter(status='open').order_by('-created_at')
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
           .values('reviewer__username', 'reviewer__id', 'reviewer__avatar')
           .annotate(weekly_pts=Sum('vote_score'))
           .order_by('-weekly_pts')[:10])
    return render(request, 'reviews/leaderboard.html', {'top': top})

class TicketViewSet(viewsets.ModelViewSet):
    queryset = Submission.objects.all().order_by('-created_at')
    serializer_class = SubmissionSerializer
    permission_classes = [permissions.IsAuthenticatedOrReadOnly]

    def perform_create(self, serializer):
        serializer.save(submitter=self.request.user)

    @action(detail=True, methods=['post'])
    def add_comment(self, request, pk=None):
        submission = self.get_object()
        serializer = ReviewSerializer(data=request.data)
        if serializer.is_valid():
            serializer.save(submission=submission, reviewer=request.user)
            return Response(serializer.data, status=status.HTTP_201_CREATED)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

class APIReviewViewSet(viewsets.ModelViewSet):
    queryset = Review.objects.all().order_by('-created_at')
    serializer_class = ReviewSerializer
    permission_classes = [permissions.IsAuthenticatedOrReadOnly]
