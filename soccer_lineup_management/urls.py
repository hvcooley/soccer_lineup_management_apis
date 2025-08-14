from django.urls import path

from . import views

urlpatterns = [
    path("", views.index, name="index"),

    #URL for Dahsboard API
    path('api/dashboard/<int:user_id>/', views.dashboard_api_view, name='dashboard-api'),

    #URL for Team Page Detail API
    path('api/team/<int:team_id>/', views.team_page_view, name='team-detail-api')
]