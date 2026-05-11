from django.shortcuts import render, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.http import JsonResponse
from django.views.decorators.csrf import csrf_exempt
from django.views.decorators.http import require_POST, require_GET
from .models import Alert, SafeZone
import json

# Create your views here.

@login_required
def dashboard_view(request):
    from user.models import SOSRequest
    from core.models import CustomUser
    
    context = {
        'active_sos_count': SOSRequest.objects.exclude(status='completed').count(),
        'total_users_count': CustomUser.objects.count(),
        'verified_alerts_count': Alert.objects.count(),
        'safe_zones_count': SafeZone.objects.count(),
    }
    return render(request, 'adminpanel/dashboard.html', context)

@login_required
def manage_alerts_view(request):
    return render(request, 'adminpanel/manage_alerts.html')

@login_required
def manage_safezones_view(request):
    return render(request, 'adminpanel/manage_safezones.html')

@login_required
def manage_sos_view(request):
    return render(request, 'adminpanel/manage_sos.html')

@login_required
def manage_users_view(request):
    return render(request, 'adminpanel/manage_users.html')

# Internal APIs for Alerts
@csrf_exempt
@login_required
@require_POST
def api_alerts_create(request):
    try:
        data = json.loads(request.body)
        alert = Alert.objects.create(
            title=data.get('title'),
            description=data.get('description'),
            category=data.get('category', 'warning'),
            location=data.get('location'),
            status=data.get('status', 'active'),
            created_by=request.user
        )
        return JsonResponse({'status': 'success', 'alert_id': alert.id})
    except Exception as e:
        return JsonResponse({'status': 'error', 'message': str(e)}, status=400)

@login_required
@require_GET
def api_alerts_list(request):
    alerts = Alert.objects.all().order_by('-timestamp')[:20]
    data = []
    for alert in alerts:
        data.append({
            'id': alert.id,
            'title': alert.title,
            'description': alert.description,
            'category': alert.category,
            'location': alert.location,
            'status': alert.status,
            'timestamp': alert.timestamp.isoformat(),
        })
    return JsonResponse({'status': 'success', 'data': data})

@csrf_exempt
@login_required
@require_POST
def api_alerts_update(request):
    try:
        data = json.loads(request.body)
        alert_id = data.get('id')
        alert = get_object_or_404(Alert, id=alert_id)
        
        alert.title = data.get('title', alert.title)
        alert.description = data.get('description', alert.description)
        alert.category = data.get('category', alert.category)
        alert.location = data.get('location', alert.location)
        alert.status = data.get('status', alert.status)
        alert.save()
        
        return JsonResponse({'status': 'success'})
    except Exception as e:
        return JsonResponse({'status': 'error', 'message': str(e)}, status=400)

@csrf_exempt
@login_required
@require_POST
def api_alerts_delete(request):
    try:
        data = json.loads(request.body)
        alert = get_object_or_404(Alert, id=data.get('id'))
        alert.delete()
        return JsonResponse({'status': 'success'})
    except Exception as e:
        return JsonResponse({'status': 'error', 'message': str(e)}, status=400)

# Internal APIs for SafeZones
@csrf_exempt
@login_required
@require_POST
def api_safezones_add(request):
    try:
        data = json.loads(request.body)
        sz = SafeZone.objects.create(
            name=data.get('name'),
            type=data.get('type'),
            latitude=data.get('latitude'),
            longitude=data.get('longitude'),
            status=data.get('status', 'open')
        )
        return JsonResponse({'status': 'success', 'safezone_id': sz.id})
    except Exception as e:
        return JsonResponse({'status': 'error', 'message': str(e)}, status=400)

@csrf_exempt
@login_required
@require_POST
def api_safezones_update(request):
    try:
        data = json.loads(request.body)
        sz_id = data.get('id')
        sz = get_object_or_404(SafeZone, id=sz_id)
        
        sz.name = data.get('name', sz.name)
        sz.type = data.get('type', sz.type)
        if 'latitude' in data:
            sz.latitude = data['latitude']
        if 'longitude' in data:
            sz.longitude = data['longitude']
        if 'status' in data:
            sz.status = data['status']
            
        sz.save()
        return JsonResponse({'status': 'success'})
    except Exception as e:
        return JsonResponse({'status': 'error', 'message': str(e)}, status=400)

@login_required
@require_GET
def api_safezones_list(request):
    zones = SafeZone.objects.all()
    data = []
    for sz in zones:
        data.append({
            'id': sz.id,
            'name': sz.name,
            'type': sz.type,
            'latitude': float(sz.latitude),
            'longitude': float(sz.longitude),
            'status': sz.status,
        })
    return JsonResponse({'status': 'success', 'data': data})

# SOS Command APIs
@login_required
@require_GET
def api_volunteer_list(request):
    from core.models import CustomUser
    volunteers = CustomUser.objects.filter(role='volunteer', is_active=True)
    data = []
    for v in volunteers:
        # Check current mission status
        from volunteer.models import RescueMission
        active_mission = RescueMission.objects.filter(volunteer=v).exclude(status='completed').first()
        data.append({
            'id': v.id,
            'username': v.get_full_name() or v.username,
            'phone': v.phone,
            'status': 'busy' if active_mission else 'available',
            'mission_id': active_mission.id if active_mission else None
        })
    return JsonResponse({'status': 'success', 'data': data})

@csrf_exempt
@login_required
@require_POST
def api_sos_dispatch(request):
    try:
        from user.models import SOSRequest
        from volunteer.models import RescueMission
        from core.models import CustomUser
        
        data = json.loads(request.body)
        sos_id = data.get('sos_id')
        volunteer_id = data.get('volunteer_id')
        
        sos = get_object_or_404(SOSRequest, id=sos_id)
        volunteer = get_object_or_404(CustomUser, id=volunteer_id, role='volunteer')
        
        if sos.status == 'completed':
            return JsonResponse({'status': 'error', 'message': 'SOS already resolved'}, status=400)
            
        # Create or update mission
        mission, created = RescueMission.objects.get_or_create(
            sos_request=sos,
            defaults={'volunteer': volunteer, 'status': 'assigned'}
        )
        
        if not created:
            mission.volunteer = volunteer
            mission.status = 'assigned'
            mission.save()
            
        # Update SOS status
        sos.status = 'accepted'
        sos.save()
        
        return JsonResponse({'status': 'success', 'mission_id': mission.id})
    except Exception as e:
        return JsonResponse({'status': 'error', 'message': str(e)}, status=400)

# User Management APIs
@login_required
@require_GET
def api_user_list(request):
    from core.models import CustomUser
    role = request.GET.get('role', 'all')
    status = request.GET.get('status', 'all')
    search = request.GET.get('search', '')
    
    users = CustomUser.objects.all().order_by('-date_joined')
    
    if role != 'all':
        users = users.filter(role=role)
    if status == 'active':
        users = users.filter(is_active=True)
    elif status == 'blocked':
        users = users.filter(is_active=False)
        
    if search:
        from django.db.models import Q
        users = users.filter(
            Q(username__icontains=search) | 
            Q(email__icontains=search) | 
            Q(first_name__icontains=search) | 
            Q(last_name__icontains=search)
        )
        
    data = []
    for u in users:
        data.append({
            'id': u.id,
            'username': u.username,
            'email': u.email,
            'full_name': u.get_full_name(),
            'role': u.role,
            'is_active': u.is_active,
            'date_joined': u.date_joined.isoformat(),
            'phone': u.phone
        })
    return JsonResponse({'status': 'success', 'data': data})

@csrf_exempt
@login_required
@require_POST
def api_user_toggle_status(request):
    try:
        from core.models import CustomUser
        data = json.loads(request.body)
        user_id = data.get('user_id')
        user = get_object_or_404(CustomUser, id=user_id)
        
        if user == request.user:
            return JsonResponse({'status': 'error', 'message': 'Cannot block yourself'}, status=400)
            
        user.is_active = not user.is_active
        user.save()
        
        return JsonResponse({'status': 'success', 'is_active': user.is_active})
    except Exception as e:
        return JsonResponse({'status': 'error', 'message': str(e)}, status=400)
