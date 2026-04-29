from django.urls import path
from . import views

urlpatterns = [
    path('', views.board_view, name='buildboard'),
    path('collab/', views.collab_board_view, name='collab_board'),
    path('new/', views.new_project_view, name='new_project'),
    path('<int:pk>/', views.project_detail_view, name='project_detail'),
    path('<int:pk>/vote/', views.project_vote_api, name='project_vote'),
    path('inbox/', views.collab_inbox_view, name='collab_inbox'),
    path('request/<int:pk>/respond/', views.respond_collab_api, name='respond_collab'),
    path('api/reaction/<int:pk>/', views.project_reaction_api, name='project_reaction_api'),
]
