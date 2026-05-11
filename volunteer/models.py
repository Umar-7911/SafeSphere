from django.db import models
from django.conf import settings
from user.models import SOSRequest

class VolunteerProfile(models.Model):
    user = models.OneToOneField(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='volunteer_profile')
    availability_status = models.BooleanField(default=True)
    total_rescues = models.PositiveIntegerField(default=0)
    rescue_centre_name = models.CharField(max_length=255, blank=True, null=True)
    rescue_centre_lat  = models.FloatField(blank=True, null=True)
    rescue_centre_lng  = models.FloatField(blank=True, null=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return f"Volunteer: {self.user.username}"

class RescueMission(models.Model):
    STATUS_CHOICES = (
        ('assigned', 'Assigned'),
        ('in_progress', 'In Progress'),
        ('completed', 'Completed'),
    )
    volunteer = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='missions')
    sos_request = models.ForeignKey(SOSRequest, on_delete=models.CASCADE, related_name='rescue_missions')
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='assigned')
    notes = models.TextField(blank=True, null=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return f"Rescue Mission {self.id} - {self.status}"
