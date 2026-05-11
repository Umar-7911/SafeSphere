from django.shortcuts import render
from django.contrib.auth.decorators import login_required
from django.http import JsonResponse
from django.views.decorators.csrf import csrf_exempt
from django.views.decorators.http import require_POST, require_GET
from .models import SOSRequest, LocationShare
import json

# User Side Views

@login_required
def dashboard_view(request):
    return render(request, 'user/dashboard.html')

@login_required
def sos_view(request):
    return render(request, 'user/sos.html')

@login_required
def map_view(request):
    return render(request, 'user/map.html')

@login_required
def alerts_view(request):
    return render(request, 'user/alerts.html')

@login_required
def share_location_view(request):
    return render(request, 'user/share_location.html')

@login_required
def first_aid_view(request):
    return render(request, 'user/first_aid.html')

# Internal APIs for SOS
@csrf_exempt
@login_required
@require_POST
def api_sos_create(request):
    try:
        data = json.loads(request.body)
        lat = data.get('latitude')
        lon = data.get('longitude')
        e_type = data.get('emergency_type', 'Not specified')
        
        sos = SOSRequest.objects.create(
            user=request.user,
            latitude=lat,
            longitude=lon,
            emergency_type=e_type,
            status='pending'
        )
        return JsonResponse({'status': 'success', 'sos_id': sos.id, 'message': 'SOS broadcasted successfully'})
    except Exception as e:
        return JsonResponse({'status': 'error', 'message': str(e)}, status=400)

@login_required
@require_GET
def api_sos_list(request):
    status_filter = request.GET.get('status', 'pending')
    
    if status_filter == 'all':
        sos_requests = SOSRequest.objects.exclude(status='completed').order_by('-created_at')
    else:
        sos_requests = SOSRequest.objects.filter(status=status_filter).order_by('-created_at')
    
    data = []
    for sos in sos_requests:
        data.append({
            'id': sos.id,
            'user_id': sos.user.id,
            'user': sos.user.get_full_name() or sos.user.username,
            'latitude': float(sos.latitude),
            'longitude': float(sos.longitude),
            'emergency_type': sos.emergency_type,
            'message': sos.message if hasattr(sos, 'message') else '',
            'status': sos.status,
            'created_at': sos.created_at.isoformat(),
            'timestamp': sos.created_at.isoformat(),
        })
    return JsonResponse({'status': 'success', 'data': data})

@csrf_exempt
@login_required
@require_POST
def api_sos_update_status(request):
    try:
        data = json.loads(request.body)
        sos_id = data.get('sos_id')
        new_status = data.get('status')
        
        if new_status not in dict(SOSRequest.STATUS_CHOICES):
            return JsonResponse({'status': 'error', 'message': 'Invalid status'}, status=400)
            
        sos = SOSRequest.objects.get(id=sos_id)
        sos.status = new_status
        sos.save()
        
        return JsonResponse({'status': 'success', 'message': f'SOS status updated to {new_status}'})
    except SOSRequest.DoesNotExist:
        return JsonResponse({'status': 'error', 'message': 'SOS request not found'}, status=404)
    except Exception as e:
        return JsonResponse({'status': 'error', 'message': str(e)}, status=400)

@csrf_exempt
@login_required
@require_POST
def api_location_share(request):
    try:
        from django.utils import timezone
        from django.urls import reverse
        from django.conf import settings
        import datetime
        import urllib.request
        import urllib.parse
        
        data = json.loads(request.body)
        phone = data.get('phone')
        
        expiry = timezone.now() + datetime.timedelta(hours=2)
        share = LocationShare.objects.create(
            user=request.user,
            is_active=True,
            expiry_time=expiry
        )
        share_url = request.build_absolute_uri(reverse('user:map')) + f'?share={share.share_link}'
        
        # Server-side SMS Dispatch via Fast2SMS
        if phone:
            message = f"Emergency! Here is my live location securely via SafeSphere: {share_url}"
            api_key = getattr(settings, 'FAST2SMS_API_KEY', '')
            print("FAST2SMS_API_KEY:", api_key)
            
            if api_key:
                try:
                    url = "https://www.fast2sms.com/dev/bulkV2"
                    
                    headers = {
                        "authorization": api_key,
                        "Content-Type": "application/json"
                    }
                    
                    payload_dict = {
                        "message": message,
                        "language": "english",
                        "route": "q",
                        "numbers": ''.join(filter(str.isdigit, str(phone)))
                    }
                    
                    payload = json.dumps(payload_dict).encode('utf-8')
                    
                    req = urllib.request.Request(url, data=payload, headers=headers, method='POST')
                    response = urllib.request.urlopen(req, timeout=5)
                    response_text = response.read().decode('utf-8')
                    
                    print(f"✅ SMS sent successfully to {phone} via Fast2SMS")
                    print("Fast2SMS Response:", response_text)
                except Exception as sms_e:
                    if hasattr(sms_e, 'read'):
                        error_resp = sms_e.read().decode('utf-8')
                        print(f"❌ Fast2SMS Gateway HTTP Error Details: {error_resp}")
                    else:
                        print(f"❌ Fast2SMS Gateway Error: {str(sms_e)}")
            else:
                # Console Mock Fallback if API key is not configured by admin
                print(f"\n[SERVER SMS DISPATCH] Fast2SMS Key not configured.")
                print(f"To: {phone}\nMessage: {message}\n")

        return JsonResponse({
            'status': 'success', 
            'share_link': str(share.share_link),
            'share_url': share_url,
            'expiry_time': share.expiry_time.isoformat()
        })
    except Exception as e:
        return JsonResponse({'status': 'error', 'message': str(e)}, status=400)
