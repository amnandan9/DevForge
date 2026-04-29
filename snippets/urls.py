from django.urls import path
from . import views

urlpatterns = [
    path('', views.vault_grid_view, name='vault_grid'),
    path('new/', views.new_snippet_view, name='new_snippet'),
    path('<int:pk>/', views.snippet_detail_view, name='snippet_detail'),
    path('<int:pk>/fork/', views.fork_snippet_view, name='fork_snippet'),
    path('api/rate/<int:pk>/', views.snippet_rate_api, name='snippet_rate'),
    path('api/reaction/<int:pk>/', views.snippet_reaction_api, name='snippet_reaction_api'),
]
