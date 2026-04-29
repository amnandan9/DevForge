from django.urls import path
from . import views

urlpatterns = [
    path('', views.feed_view, name='feed'),
    path('new/', views.new_log_view, name='new_log'),
    path('digest/<str:username>/', views.weekly_digest_view, name='weekly_digest'),
]
