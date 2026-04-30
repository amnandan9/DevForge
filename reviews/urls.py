from django.urls import path, include
from rest_framework.routers import DefaultRouter
from . import views

router = DefaultRouter()
router.register(r'tickets', views.TicketViewSet)
router.register(r'reviews', views.APIReviewViewSet)

urlpatterns = [
    path('', views.submission_list_view, name='review_list'),
    path('new/', views.new_submission_view, name='new_submission'),
    path('<int:pk>/', views.submission_detail_view, name='submission_detail'),
    path('<int:pk>/vote/', views.submission_vote_api, name='submission_vote'),
    path('review-item/<int:pk>/vote/', views.review_vote_api, name='review_vote'),
    path('review-item/<int:pk>/approve/', views.approve_review_view, name='approve_review'),
    path('leaderboard/', views.leaderboard_view, name='leaderboard'),
    path('api/', include(router.urls)),
]
