from user.models import SOSRequest

def admin_sidebar_context(request):
    if request.user.is_authenticated and getattr(request.user, 'role', '') == 'admin':
        pending_sos_count = SOSRequest.objects.exclude(status='completed').count()
        return {'pending_sos_count': pending_sos_count}
    return {}
