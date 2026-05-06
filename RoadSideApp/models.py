# users/models.py
from django.db import models
from django.contrib.auth.models import AbstractUser,Group, Permission
from django.conf import settings

class CustomUser(AbstractUser):
    username = models.CharField(max_length=150, unique=True)  # Override username field without validators
    is_assistance = models.BooleanField(default=False)
    is_customer = models.BooleanField(default=False)
    is_admin = models.BooleanField(default=False)
    phone_number = models.CharField(max_length=15, blank=True, null=True)
    
    groups = models.ManyToManyField(
        Group,
        related_name='customuser_set',  # Custom related name for reverse relation
        blank=True
    )
    user_permissions = models.ManyToManyField(
        Permission,
        related_name='customuser_set',  # Custom related name for reverse relation
        blank=True
    )

    def save(self, *args, **kwargs):
        if self.is_admin:
            # Make all other users non-admin
            CustomUser.objects.exclude(id=self.id).update(is_admin=False)

            # Give Django admin permissions
            self.is_staff = True
            self.is_superuser = True

        super().save(*args, **kwargs)

    def __str__(self):
        return self.username

class ServiceType(models.Model):
    name = models.CharField(max_length=100)

    def __str__(self):
        return self.name.strip()

class Assistance(models.Model):
    user = models.OneToOneField(CustomUser, on_delete=models.CASCADE)
    service_type = models.ManyToManyField(ServiceType, related_name='assistance_providers')
    about_service = models.TextField(blank=True, null=True)
    phone_number = models.CharField(max_length=15, blank=True, null=True)

    def __str__(self):
        service_types = ", ".join([st.name for st in self.service_type.all()])
        return f"{self.user.username} - {service_types}"

class Location(models.Model):
    # Define location fields
    city = models.CharField(max_length=100)
    area = models.CharField(max_length=100)
    address = models.TextField(default='')
    landmark = models.CharField(max_length=200, default='')
    phone_number = models.CharField(max_length=15, default='')

    # Optional: If you want to relate the Location to a User model
    user = models.ForeignKey('CustomUser', on_delete=models.SET_NULL, null=True, blank=True, related_name='locations')

    def __str__(self):
        return f"{self.area}, {self.city}"

    class Meta:
        verbose_name = 'Location'
        verbose_name_plural = 'Locations'


class Complaint(models.Model):
    STATUS_CHOICES = [
        ('pending', 'Pending'),
        ('in_progress', 'In Progress'),
        ('completed', 'Completed'),
        ('cancelled', 'Cancelled'),
    ]

    cust_user = models.ForeignKey(CustomUser, on_delete=models.CASCADE, related_name='customer_complaints')
    problem_type = models.CharField(max_length=100)
    description = models.TextField()
    area = models.CharField(max_length=100)
    city = models.CharField(max_length=100)
    address = models.TextField()
    phone_number = models.CharField(max_length=15)
    created_at = models.DateTimeField(auto_now_add=True)
    feedback_submitted_at = models.DateTimeField(null=True, blank=True)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='pending')
    assistance_user = models.ForeignKey(Assistance, on_delete=models.SET_NULL, null=True, blank=True)
    feedback = models.TextField(blank=True, null=True)
    feedback_submitted = models.BooleanField(default=False)

    def __str__(self):
        return f"{self.problem_type} - {self.cust_user.username}"


class Notification(models.Model):
    NOTIFICATION_TYPES = (
        ('service_canceled', 'Service Canceled'),
        ('complaint_rejected', 'Complaint Rejected'),
        ('other', 'Other')
    )
    
    user = models.ForeignKey(CustomUser, on_delete=models.CASCADE, related_name='notifications')
    title = models.CharField(max_length=255)
    message = models.TextField()
    notification_type = models.CharField(max_length=50, choices=NOTIFICATION_TYPES)
    complaint = models.ForeignKey(Complaint, on_delete=models.CASCADE, null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    is_read = models.BooleanField(default=False)

    class Meta:
        ordering = ['-created_at']

    def __str__(self):
        return f"{self.notification_type} - {self.title}"
