from django.urls import path
from . import views

urlpatterns = [
    path('', views.board_view, name='buildboard'),
    path('collab/', views.collab_board_view, name='collab_board'),
    path('new/', views.new_project_view, name='new_project'),
    path('<int:pk>/', views.project_detail_view, name='project_detail'),
    path('inbox/', views.collab_inbox_view, name='collab_inbox'),
]
