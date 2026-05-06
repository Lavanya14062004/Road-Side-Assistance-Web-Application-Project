# RoadSideApp/utils.py
from django.core.mail import send_mail
from django.conf import settings

def send_assignment_email(assistant_email, complaint_id):
    send_mail(
        'New Complaint Assigned',
        f'Hello, you have been assigned complaint ID: {complaint_id}.',
        settings.EMAIL_HOST_USER,
        [assistant_email],
        fail_silently=False
    )
