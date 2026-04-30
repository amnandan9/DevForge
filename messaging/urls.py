from django.urls import path
from . import views

urlpatterns = [
    path('', views.inbox_view, name='inbox'),
    path('chat/<str:username>/', views.chat_detail_view, name='chat_detail'),
    path('api/send/<str:username>/', views.send_message_api, name='send_message_api'),
]
