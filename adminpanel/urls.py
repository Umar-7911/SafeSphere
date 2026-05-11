from django.urls import path
from . import views

app_name = 'adminpanel'

urlpatterns = [
    path('dashboard/', views.dashboard_view, name='dashboard'),
    path('alerts/', views.manage_alerts_view, name='manage_alerts'),
    path('safezones/', views.manage_safezones_view, name='manage_safezones'),
    path('sos-requests/', views.manage_sos_view, name='manage_sos'),
    path('users/', views.manage_users_view, name='manage_users'),
    
    # APIs
    path('api/alerts/create/', views.api_alerts_create, name='api_alerts_create'),
    path('api/alerts/', views.api_alerts_list, name='api_alerts_list'),
    path('api/alerts/update/', views.api_alerts_update, name='api_alerts_update'),
    path('api/alerts/delete/', views.api_alerts_delete, name='api_alerts_delete'),
    path('api/safezones/add/', views.api_safezones_add, name='api_safezones_add'),
    path('api/safezones/update/', views.api_safezones_update, name='api_safezones_update'),
    path('api/safezones/', views.api_safezones_list, name='api_safezones_list'),
    path('api/volunteers/', views.api_volunteer_list, name='api_volunteer_list'),
    path('api/sos/dispatch/', views.api_sos_dispatch, name='api_sos_dispatch'),
    path('api/users/', views.api_user_list, name='api_user_list'),
    path('api/users/toggle-status/', views.api_user_toggle_status, name='api_user_toggle_status'),
]
