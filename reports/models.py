from django.db import models
from django.contrib.auth.models import User

class Report(models.Model):
    CATEGORY_CHOICES = [
        ('pothole', '🕳️ Pothole'),
        ('water_leak', '💧 Water Leak'),
        ('electricity', '⚡ Electricity Fault'),
        ('waste', '🗑️ Waste Collection'),
        ('other', '📋 Other'),
    ]
    
    STATUS_CHOICES = [
        ('pending', 'Pending'),
        ('assigned', 'Assigned'),
        ('in_progress', 'In Progress'),
        ('resolved', 'Resolved'),
    ]
    
    # Basic fields
    user = models.ForeignKey(User, on_delete=models.CASCADE, null=True, blank=True)
    title = models.CharField(max_length=200)
    description = models.TextField()
    category = models.CharField(max_length=50, choices=CATEGORY_CHOICES)
    status = models.CharField(max_length=50, choices=STATUS_CHOICES, default='pending')
    location = models.CharField(max_length=300)
    
    # Location coordinates (for map)
    latitude = models.DecimalField(max_digits=10, decimal_places=7, null=True, blank=True)
    longitude = models.DecimalField(max_digits=10, decimal_places=7, null=True, blank=True)
    
    # Photo
    photo = models.ImageField(upload_to='reports/', null=True, blank=True)
    
    # Technical fields (for Robert)
    technical_notes = models.TextField(blank=True, null=True, help_text="Optional technical observations")
    measurements = models.CharField(max_length=100, blank=True, null=True, help_text="e.g., 40cm wide, 15cm deep")
    
    # Assignment and tracking
    assigned_to = models.CharField(max_length=200, blank=True, null=True, help_text="Department or person assigned")
    estimated_response_days = models.IntegerField(default=5, help_text="Estimated days for response")
    
    # Verification
    verified = models.BooleanField(default=False)
    verified_at = models.DateTimeField(null=True, blank=True)
    verification_photo = models.ImageField(upload_to='verifications/', null=True, blank=True)
    verification_rating = models.IntegerField(null=True, blank=True, choices=[(1, 'Poor'), (2, 'Fair'), (3, 'Good'), (4, 'Very Good'), (5, 'Excellent')])
    
    # Timestamps
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    resolved_at = models.DateTimeField(null=True, blank=True)
    
    def __str__(self):
        return f"#{self.id}: {self.title} - {self.status}"
    
    def get_location_history(self):
        """Get previous reports at same location"""
        return Report.objects.filter(
            location__icontains=self.location.split(',')[0] if ',' in self.location else self.location,
            id__lt=self.id
        ).order_by('-created_at')