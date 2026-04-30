from django.urls import path
from django.contrib.auth import views as auth_views
from . import views

urlpatterns = [
    path('signup/', views.signup_view, name='signup'),
    path('login/', auth_views.LoginView.as_view(template_name='accounts/login.html'), name='login'),
    path('logout/', auth_views.LogoutView.as_view(next_page='/'), name='logout'),
    path('@<str:username>/', views.profile_view, name='profile'),
    path('notifications/', views.notifications_view, name='notifications'),
    path('notifications/read/', views.mark_notifications_read, name='mark_notifications_read'),
    path('settings/', views.settings_view, name='settings'),
    path('help/', views.help_faq_view, name='help'),
    path('suggestions/', views.community_suggestions_view, name='community_suggestions'),
    path('suggestions/vote/<int:pk>/', views.vote_suggestion_api, name='vote_suggestion_api'),
    path('site-review/submit/', views.submit_site_review_view, name='submit_site_review'),
    path('admin/heatmap/<str:username>/', views.admin_adjust_heatmap, name='admin_adjust_heatmap'),
    path('terminal/', views.terminal_view, name='terminal'),
    path('terminal/api/', views.terminal_command_api, name='terminal_api'),
    path('admin-dash/', views.superuser_dashboard, name='admin_dashboard'),
]

