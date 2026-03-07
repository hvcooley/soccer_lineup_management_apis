from django.urls import path

from . import views

urlpatterns = [
    # Auth endpoints
    path('api/auth/register/', views.register_view, name='register'),
    path('api/auth/login/', views.login_view, name='login'),
    path('api/auth/logout/', views.logout_view, name='logout'),

    #URL for Dahsboard API
    # No longer needs user_id in URL - the authenticated user is determined from the token
    path('api/dashboard/', views.dashboard_api_view, name='dashboard-api'),

    #URL for Team Page Detail API
    path('api/team/<int:team_id>/', views.team_page_view, name='team-detail-api'),
]
