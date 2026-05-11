from django.shortcuts import render, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.http import JsonResponse
from django.views.decorators.csrf import csrf_exempt
from django.views.decorators.http import require_POST
from user.models import SOSRequest
from .models import RescueMission, VolunteerProfile
import json

# Volunteer Side Views

@login_required
def dashboard_view(request):
    from django.utils import timezone
    import datetime
    today_start = timezone.now().replace(hour=0, minute=0, second=0, microsecond=0)

    active_sos_count = SOSRequest.objects.filter(status='pending').count()
    assigned_count   = RescueMission.objects.filter(
        volunteer=request.user,
        status__in=['assigned', 'in_progress']
    ).count()
    completed_today  = RescueMission.objects.filter(
        volunteer=request.user,
        status='completed',
        updated_at__gte=today_start
    ).count()

    return render(request, 'volunteer/dashboard.html', {
        'active_sos_count': active_sos_count,
        'assigned_count':   assigned_count,
        'completed_today':  completed_today,
    })

@login_required
def sos_list_view(request):
    sos_requests = SOSRequest.objects.filter(status='pending').order_by('-created_at')
    return render(request, 'volunteer/sos_list.html', {'sos_requests': sos_requests})

@login_required
def active_rescue_view(request):
    missions = RescueMission.objects.filter(
        volunteer=request.user,
        status__in=['assigned', 'in_progress']
    ).select_related('sos_request', 'sos_request__user').order_by('-created_at')
    return render(request, 'volunteer/active_rescue.html', {'missions': missions})

@login_required
def completed_view(request):
    missions = RescueMission.objects.filter(
        volunteer=request.user,
        status='completed'
    ).select_related('sos_request', 'sos_request__user').order_by('-updated_at')
    return render(request, 'volunteer/completed.html', {'missions': missions})

@login_required
def sos_detail_view(request, sos_id):
    sos = get_object_or_404(SOSRequest, id=sos_id)
    return render(request, 'volunteer/sos_detail.html', {'sos': sos})

@login_required
def rescue_navigation_view(request, mission_id):
    mission = get_object_or_404(RescueMission, id=mission_id, volunteer=request.user)
    return render(request, 'volunteer/rescue_navigation.html', {'mission': mission})

@login_required
def rescue_completion_view(request, mission_id):
    mission = get_object_or_404(RescueMission, id=mission_id, volunteer=request.user)
    return render(request, 'volunteer/rescue_completion.html', {'mission': mission})

@login_required
def profile_view(request):
    profile, _ = VolunteerProfile.objects.get_or_create(user=request.user)
    if request.method == 'POST':
        import json
        try:
            data = json.loads(request.body)
            profile.rescue_centre_name = data.get('rescue_centre_name', '')
            profile.rescue_centre_lat  = data.get('rescue_centre_lat')
            profile.rescue_centre_lng  = data.get('rescue_centre_lng')
            profile.save()
            return JsonResponse({'status': 'success'})
        except Exception as e:
            return JsonResponse({'status': 'error', 'message': str(e)}, status=400)
    return render(request, 'volunteer/profile.html', {'profile': profile})

@login_required
def api_profile_get(request):
    profile, _ = VolunteerProfile.objects.get_or_create(user=request.user)
    return JsonResponse({
        'status': 'success',
        'rescue_centre_name': profile.rescue_centre_name or '',
        'rescue_centre_lat':  profile.rescue_centre_lat,
        'rescue_centre_lng':  profile.rescue_centre_lng,
    })

# Internal APIs for Missions
@csrf_exempt
@login_required
@require_POST
def api_mission_assign(request):
    try:
        data = json.loads(request.body)
        sos_id = data.get('sos_id')
        sos = get_object_or_404(SOSRequest, id=sos_id)
        
        if sos.status != 'pending':
            return JsonResponse({'status': 'error', 'message': 'SOS already accepted'}, status=400)
            
        # Update SOS status
        sos.status = 'accepted'
        sos.save()
        
        # Create Rescue Mission
        mission = RescueMission.objects.create(
            volunteer=request.user,
            sos_request=sos,
            status='assigned'
        )
        
        return JsonResponse({
            'status': 'success', 
            'mission_id': mission.id,
            'message': 'Mission assigned successfully'
        })
    except Exception as e:
        return JsonResponse({'status': 'error', 'message': str(e)}, status=400)

@csrf_exempt
@login_required
@require_POST
def api_mission_complete(request):
    try:
        data = json.loads(request.body)
        mission_id = data.get('mission_id')
        notes = data.get('notes', '')
        
        mission = get_object_or_404(RescueMission, id=mission_id, volunteer=request.user)
        
        # Update Mission
        mission.status = 'completed'
        mission.notes = notes
        mission.save()
        
        # Update SOS
        sos = mission.sos_request
        sos.status = 'completed'
        sos.save()
        
        # Update Volunteer Stats
        profile, created = VolunteerProfile.objects.get_or_create(user=request.user)
        profile.total_rescues += 1
        profile.save()
        
        return JsonResponse({'status': 'success', 'message': 'Mission completed successfully'})
    except Exception as e:
        return JsonResponse({'status': 'error', 'message': str(e)}, status=400)
