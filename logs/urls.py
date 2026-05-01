from django.urls import path
from . import views

urlpatterns = [
    path('', views.home_view, name='home'),
    path('dashboard/', views.home_view, name='dashboard'),
    path('feed/', views.feed_view, name='feed'),

    path('new/', views.new_log_view, name='new_log'),
    path('digest/<str:username>/', views.weekly_digest_view, name='weekly_digest'),
    path('api/heatmap/<str:username>/', views.heatmap_data_view, name='heatmap_data'),
    path('api/reaction/<int:pk>/', views.reaction_api, name='reaction_api'),
]
