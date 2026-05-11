from django.urls import path
from . import views

app_name = 'user'

urlpatterns = [
    path('dashboard/', views.dashboard_view, name='dashboard'),
    path('sos/', views.sos_view, name='sos'),
    path('map/', views.map_view, name='map'),
    path('alerts/', views.alerts_view, name='alerts'),
    path('share-location/', views.share_location_view, name='share_location'),
    path('first-aid/', views.first_aid_view, name='first_aid'),
    
    # APIs
    path('api/sos/create/', views.api_sos_create, name='api_sos_create'),
    path('api/sos/list/', views.api_sos_list, name='api_sos_list'),
    path('api/sos/update-status/', views.api_sos_update_status, name='api_sos_update_status'),
    path('api/location/share/', views.api_location_share, name='api_location_share'),
]
