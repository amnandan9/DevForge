from django.urls import path
from . import views

urlpatterns = [
    path('', views.submission_list_view, name='review_list'),
    path('new/', views.new_submission_view, name='new_submission'),
    path('<int:pk>/', views.submission_detail_view, name='submission_detail'),
    path('<int:pk>/vote/', views.submission_vote_api, name='submission_vote'),
    path('review-item/<int:pk>/vote/', views.review_vote_api, name='review_vote'),
    path('review-item/<int:pk>/approve/', views.approve_review_view, name='approve_review'),
    path('leaderboard/', views.leaderboard_view, name='leaderboard'),
]
