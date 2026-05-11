from django.db import models
from django.conf import settings

class SafeZone(models.Model):
    STATUS_CHOICES = (
        ('open', 'Open'),
        ('full', 'Full'),
        ('closed', 'Closed'),
    )
    name = models.CharField(max_length=255)
    type = models.CharField(max_length=100) # hospital, shelter, food
    latitude = models.DecimalField(max_digits=9, decimal_places=6)
    longitude = models.DecimalField(max_digits=9, decimal_places=6)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='open')
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return self.name

class Alert(models.Model):
    CATEGORY_CHOICES = (
        ('emergency', 'Emergency'),
        ('warning', 'Warning'),
        ('safe', 'Safe'),
    )
    STATUS_CHOICES = (
        ('active', 'Active'),
        ('resolved', 'Resolved'),
    )
    title = models.CharField(max_length=255)
    description = models.TextField()
    category = models.CharField(max_length=20, choices=CATEGORY_CHOICES, default='warning')
    location = models.CharField(max_length=255)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='active')
    created_by = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='alerts_created')
    timestamp = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.title
