from django.urls import path
from . import views

app_name = 'volunteer'

urlpatterns = [
    path('dashboard/', views.dashboard_view, name='dashboard'),
    path('sos-requests/', views.sos_list_view, name='sos_list'),
    path('active-rescue/', views.active_rescue_view, name='active_rescue'),
    path('completed/', views.completed_view, name='completed'),
    path('sos-detail/<int:sos_id>/', views.sos_detail_view, name='sos_detail'),
    path('navigation/<int:mission_id>/', views.rescue_navigation_view, name='rescue_navigation'),
    path('completion/<int:mission_id>/', views.rescue_completion_view, name='rescue_completion'),
    path('profile/', views.profile_view, name='profile'),

    # APIs
    path('api/profile/', views.api_profile_get, name='api_profile_get'),
    path('api/mission/assign/', views.api_mission_assign, name='api_mission_assign'),
    path('api/mission/complete/', views.api_mission_complete, name='api_mission_complete'),
]
