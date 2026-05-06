# Create your views here.
from django.core.mail import send_mail
from django.conf import settings
from django.core.mail import EmailMessage
from django.shortcuts import render, redirect
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.decorators import login_required, user_passes_test
from django.contrib.admin.views.decorators import staff_member_required
from .forms import *
from .models import CustomUser, Assistance, ServiceType, Complaint, Location, Notification
from django.contrib import messages
from django.contrib.auth import login, authenticate,logout
from django.contrib.auth.forms import AuthenticationForm
from django.db.models import Q
from django.db import models
from django.utils import timezone
import logging

logger = logging.getLogger(__name__)

def home(request):
    return render(request,"index.html")

# View for Assistance User Registration
def register_assistance_user(request):
    try:
        if request.method == 'POST':
            user_form = AssistanceUserRegisterForm(request.POST)
            location_form = LocationForm(request.POST)
            assistance_form = AssistanceUserCreationForm(request.POST)
            
            if all([user_form.is_valid(), location_form.is_valid(), assistance_form.is_valid()]):
                # Save user
                user = user_form.save()
                
                # Save location
                location = location_form.save(commit=False)
                location.user = user
                location.save()
                
                # Save assistance with service types
                assistance = assistance_form.save(commit=False)
                assistance.user = user
                assistance.save()
                # Save the many-to-many relationships
                assistance_form.save_m2m()
                
                login(request, user)
                return redirect('RoadSideApp:home')
            else:
                print("Form errors:")
                print("User form:", user_form.errors)
                print("Location form:", location_form.errors)
                print("Assistance form:", assistance_form.errors)
        else:
            user_form = AssistanceUserRegisterForm()
            location_form = LocationForm()
            assistance_form = AssistanceUserCreationForm()
            
        return render(request, 'AssistaceUserRegister.html', {
            'user_form': user_form,
            'location_form': location_form,
            'assistance_form': assistance_form
        })
    except Exception as e:
        print("Registration error:", str(e))
        return render(request, 'AssistaceUserRegister.html', {
            'error_message': str(e)
        })

# View for Customer Registration
def register_customer_user(request):
    if request.method == 'POST':
        user_form = CustomerUserRegisterForm(request.POST)
        location_form = LocationForm(request.POST)
        #if user_form.is_valid():
          #  user = user_form.save()
        if user_form.is_valid():
            user = user_form.save(commit=False)

            phone = request.POST.get('phone_number')   
            user.phone_number = phone

            user.save()
            if location_form.is_valid():
                location = location_form.save(commit=False)
                location.user = user
                location.phone_number = phone
                location.save()
            login(request, user)  # Log in after registration
            return redirect('RoadSideApp:home')
    else:
        user_form = CustomerUserRegisterForm()
        location_form = LocationForm()

    return render(request, 'CustomerRegister.html', {'user_form': user_form, 'location_form': location_form})

# Login View (Shared for all user types)
def login_user(request):
    if request.method == 'POST':
        form = AuthenticationForm(request, data=request.POST)  # Pass request and data together
        if form.is_valid():
            user = form.get_user()  # Get the user from the form after validation
            login(request, user)  # Log the user in
            return redirect('RoadSideApp:home')  # Redirect after successful login
    else:
        form = AuthenticationForm()  # Create an empty form for GET request

    return render(request, 'Login.html', {'form': form})


def logout_view(request):
    logout(request)
    return redirect('RoadSideApp:login')  # Redirects to login page after logout
def is_admin(user):
    print(f"Checking admin status for {user}: is_staff={user.is_staff}, is_superuser={user.is_superuser}, is_admin={user.is_admin}")
    return user.is_staff or user.is_superuser or user.is_admin

@staff_member_required
def approve_users(request):
    if request.method == 'POST':
        user_id = request.POST.get('user_id')
        action = request.POST.get('action')
        
        if user_id and action:
            user = CustomUser.objects.get(id=user_id)
            if action == 'approve':
                user.is_active = True
                user.save()
            elif action == 'reject':
                user.delete()
    
    # Get all complaints for admin view
    complaints = Complaint.objects.all().order_by('-created_at')
    
    # Get all users except superusers and staff
    users = CustomUser.objects.filter(is_superuser=False, is_staff=False)
    
    # Get unread notifications for service cancellations
    notifications = Notification.objects.filter(
        user=request.user,
        is_read=False,
        notification_type='service_canceled'
    ).order_by('-created_at')
    
    context = {
        'users': users,
        'notifications': notifications,
        'complaints': complaints,
    }
    
    return render(request, 'approve_users.html', context)

@login_required
def update_service(request):
    # Get or create assistance profile
    try:
        assistance = request.user.assistance
    except Assistance.DoesNotExist:
        assistance = Assistance.objects.create(user=request.user)

    # Get or create location
    try:
        location = Location.objects.get(user=request.user)
    except Location.DoesNotExist:
        location = Location.objects.create(user=request.user)
    
    if request.method == 'POST':
        form = AssistanceServiceUpdateForm(request.POST, instance=assistance)
        if form.is_valid():
            # Save assistance form
            assistance = form.save()
            
            # Update location
            location.phone_number = form.cleaned_data['phone_number']
            location.city = form.cleaned_data['city']
            location.area = form.cleaned_data['area']
            location.save()
            
            messages.success(request, 'Your services and location details have been updated successfully!')
            return redirect('RoadSideApp:home')
        else:
            messages.error(request, 'Please correct the errors below.')
    else:
        # Initialize form with both assistance and location data
        initial_data = {
            'phone_number': location.phone_number if location else '',
            'city': location.city if location else '',
            'area': location.area if location else '',
        }
        form = AssistanceServiceUpdateForm(instance=assistance, initial=initial_data)

    context = {
        'form': form,
        'location': location,
    }
    return render(request, 'UpdateService.html', context)

    

@login_required
def view_complaints(request):
    complaints = Complaint.objects.filter(cust_user__exact=request.user.id)
    return render(request, 'ViewComplaints.html', {'complaints': complaints})

@login_required
def file_complaint(request):
    print("\n=== Starting file_complaint view ===")  # Debug print
    if request.method == 'POST':
        print("\n=== POST request received ===")  # Debug print
        form = ComplaintForm(request.POST, request.FILES)
        print(f"\nForm data: {request.POST}")  # Debug print
        
        if form.is_valid():
            print("\n=== Form is valid ===")  # Debug print
            complaint = form.save(commit=False)
            complaint.cust_user = request.user
            complaint.status = 'pending'
            complaint.save()
            print(f"\n=== Complaint saved successfully ===")
            print(f"Complaint ID: {complaint.id}")
            print(f"Status: {complaint.status}")
            print(f"Customer: {complaint.cust_user.username}")
            print(f"Problem Type: {complaint.problem_type}")
            print(f"Area: {complaint.area}")
            print(f"City: {complaint.city}\n")
            return redirect('RoadSideApp:view_complaints')
        else:
            print(f"\n=== Form validation errors: {form.errors} ===")  # Debug print
    else:
        form = ComplaintForm()
        print("\n=== New form created for GET request ===")  # Debug print

    return render(request, 'FileComplaints.html', {'form': form})

@staff_member_required
def assign_assistance(request, complaint_id):
    if request.method == 'POST':
        assistance_id = request.POST.get('assistance_id')
        complaint = Complaint.objects.get(id=complaint_id)
        assistance = Assistance.objects.get(id=assistance_id)
        
        complaint.assistance_user = assistance
        complaint.status = 'pending'  # Keep as pending until provider accepts
        complaint.save()

        # Send email to assistance user
        subject = 'New Complaint Assignment'
        message = f'''
        Hello {assistance.user.username},

        You have been assigned a new complaint:
        Customer: {complaint.cust_user.username}
        Problem Type: {complaint.problem_type}
        Location: {complaint.area},{complaint.address}, {complaint.city}
        Description: {complaint.description}

        Please log in to the RoadSide Assistance web application to accept or reject this complaint.
        '''

        try:
            # Use EmailMessage for more robust email sending
            email = EmailMessage(
                subject,
                message,
                settings.EMAIL_HOST_USER,
                [assistance.user.email]
            )
            email.send(fail_silently=False)
            
            # Create notification for the assistance user
            Notification.objects.create(
                user=assistance.user,
                title="New Complaint Assignment",
                message=f"You have been assigned to complaint #{complaint.id}",
                notification_type='assignment',
                complaint=complaint
            )

            messages.success(request, 'Assistance assigned successfully and notification email sent.')
        except Exception as e:
            # Log the error and show a user-friendly message
            logger.error(f"Email sending failed: {str(e)}")
            messages.error(request, 'Assistance assigned, but email notification failed.')

        return redirect('RoadSideApp:approve_users')
    
    assistances = Assistance.objects.filter(user__is_active=True)
    complaint = Complaint.objects.get(id=complaint_id)
    return render(request, 'assign_assistance.html', {'assistances': assistances, 'complaint': complaint})

@login_required
def view_complaints_assist(request):
    assistance_id = Assistance.objects.get(user_id=request.user.id)
    complaints = Complaint.objects.filter(assistance_user__exact=assistance_id.id)
    
    if request.method == 'POST':
        complaint_id = request.POST.get('complaint_id')
        action = request.POST.get('action')
        
        try:
            complaint = Complaint.objects.get(id=complaint_id)
            if action == 'approve':
                if complaint.status == 'pending':  # Only allow approve if pending
                    complaint.status = 'in_progress'
                    complaint.save()
                    # Create notification for admin about service acceptance
                    admin_users = CustomUser.objects.filter(is_staff=True)
                    for admin in admin_users:
                        Notification.objects.create(
                            user=admin,
                            title=f"Service Accepted by {request.user.username}",
                            message=f"Service provider {request.user.username} has accepted the service for complaint #{complaint.id}. "
                                    f"Customer: {complaint.cust_user.username}, "
                                    f"Problem: {complaint.problem_type}, "
                                    f"Location: {complaint.area}, {complaint.city}",
                            notification_type='service_accepted',
                            complaint=complaint
                        )
            elif action == 'reject':
                if complaint.status in ['pending', 'in_progress']:  # Only allow reject if pending or in progress
                    complaint.status = 'cancelled'
                    complaint.save()
                    # Create notification for admin about service cancellation
                    admin_users = CustomUser.objects.filter(is_staff=True)
                    for admin in admin_users:
                        Notification.objects.create(
                            user=admin,
                            title=f"Service Cancelled by {request.user.username}",
                            message=f"Service provider {request.user.username} has cancelled the service for complaint #{complaint.id}. "
                                    f"Customer: {complaint.cust_user.username}, "
                                    f"Problem: {complaint.problem_type}, "
                                    f"Location: {complaint.area}, {complaint.city}",
                            notification_type='service_cancelled',
                            complaint=complaint
                        )
            
            return redirect('RoadSideApp:view_complaints_assist')
        except Complaint.DoesNotExist:
            pass
    
    return render(request, 'ViewComplaints_assist.html', {'complaints': complaints})

@login_required
def submit_feedback(request, complaint_id):
    try:
        complaint = Complaint.objects.get(id=complaint_id, cust_user=request.user)
    except Complaint.DoesNotExist:
        return redirect('RoadSideApp:home')  # Handle non-existent complaint

    if request.method == 'POST':
        feedback = request.POST.get('feedback')
        complaint.feedback = feedback
        complaint.feedback_submitted = True
        complaint.status = 'closed'
        complaint.feedback_submitted_at = timezone.now()
        complaint.save()
        return redirect('RoadSideApp:home')  # Redirect after feedback submission

    return render(request, 'SubmitFeedback.html', {'complaint': complaint})


@staff_member_required
def view_feedback(request):
    feedbacks = Complaint.objects.filter(feedback_submitted=True).order_by('-created_at')
    return render(request, 'ViewFeedback.html', {'feedbacks': feedbacks})


@login_required
@user_passes_test(is_admin)  # Only allow admin users
def fix_assistance_services(request):
    # Create service types if they don't exist
    service_types = {
        'Fuel supply': ServiceType.objects.get_or_create(name='Fuel supply')[0],
        'Towing': ServiceType.objects.get_or_create(name='Towing')[0],
        'Battery changing': ServiceType.objects.get_or_create(name='Battery changing')[0],
        'Engine issue': ServiceType.objects.get_or_create(name='Engine issue')[0],
        'Wheels changing': ServiceType.objects.get_or_create(name='Wheels changing')[0]
    }

    # Update any existing 'Fuel delivery' service types to 'Fuel supply'
    try:
        old_service = ServiceType.objects.get(name='Fuel delivery')
        old_service.name = 'Fuel supply'
        old_service.save()
        print("Updated 'Fuel delivery' to 'Fuel supply'")
    except ServiceType.DoesNotExist:
        pass

    # Get all assistance providers
    providers = Assistance.objects.all()
    
    # Debug information before changes
    print("\nBefore fixes:")
    for provider in providers:
        print(f"\nProvider: {provider.user.username}")
        print(f"Services: {[s.name for s in provider.service_type.all()]}")
        print(f"Locations: {[f'{l.area}, {l.city}' for l in provider.user.locations.all()]}")

    # Ensure each provider has at least one service type
    for provider in providers:
        if not provider.service_type.exists():
            # Assign all service types if none exist
            for service_type in service_types.values():
                provider.service_type.add(service_type)
            provider.save()
            print(f"\nFixed services for provider: {provider.user.username}")

        # Check if provider has locations
        if not provider.user.locations.exists():
            # Create a default location if none exists
            Location.objects.get_or_create(
                user=provider.user,
                city='Vijayawada',
                area='Default Area',
                defaults={
                    'address': 'Default Address',
                    'landmark': 'Default Landmark'
                }
            )
            print(f"\nAdded default location for provider: {provider.user.username}")

    # Debug information after changes
    print("\nAfter fixes:")
    providers = Assistance.objects.all()
    for provider in providers:
        print(f"\nProvider: {provider.user.username}")
        print(f"Services: {[s.name for s in provider.service_type.all()]}")
        print(f"Locations: {[f'{l.area}, {l.city}' for l in provider.user.locations.all()]}")

    return redirect('RoadSideApp:debug_service_types')

@login_required
@user_passes_test(is_admin)
def view_feedback(request):
    complaints_with_feedback = Complaint.objects.filter(
        feedback_submitted=True
    ).select_related('cust_user', 'assistance_user')
    
    return render(request, 'view_feedback.html', {
        'complaints': complaints_with_feedback
    })

@staff_member_required
def debug_service_types(request):
    assistance_providers = Assistance.objects.all().prefetch_related(
        'service_type',
        'user'
    )
    context = {
        'providers': assistance_providers,
    }
    return render(request, 'debug_service_types.html', context)

@staff_member_required
def view_notifications(request):
    notifications = Notification.objects.filter(user=request.user).order_by('-created_at')
    
    # Mark all as read
    if request.method == 'POST':
        notification_id = request.POST.get('notification_id')
        if notification_id:
            try:
                notification = Notification.objects.get(id=notification_id, user=request.user)
                notification.is_read = True
                notification.save()
            except Notification.DoesNotExist:
                pass
        elif request.POST.get('mark_all_read'):
            Notification.objects.filter(user=request.user, is_read=False).update(is_read=True)
    
    return render(request, 'Notifications.html', {'notifications': notifications})

@login_required
def pending_complaints(request):
    # Get all complaints that don't have an assistance user assigned
    complaints = Complaint.objects.all().order_by('-created_at')
    
    context = {
        'complaints': complaints,
    }
    return render(request, 'pending_complaints.html', context)

@user_passes_test(is_admin)
def debug_complaints(request):
    print("\nListing all complaints in database:")
    all_complaints = Complaint.objects.all().order_by('-created_at')
    for complaint in all_complaints:
        print(f"ID: {complaint.id}")
        print(f"User: {complaint.cust_user}")
        print(f"Type: {complaint.problem_type}")
        print(f"Status: {complaint.status}")
        print(f"Created: {complaint.created_at}")
        print("---")
    
    context = {
        'all_complaints': all_complaints,
        'open_complaints': Complaint.objects.filter(status='open'),
        'in_progress_complaints': Complaint.objects.filter(status='in_progress'),
        'resolved_complaints': Complaint.objects.filter(status='resolved')
    }
    return render(request, 'debug_complaints.html', context)

@login_required
def create_assistance(request, user_id):
    if request.method == 'POST':
        form = AssistanceUserCreationForm(request.POST)
        if form.is_valid():
            assistance = form.save(commit=False)
            assistance.user = CustomUser.objects.get(id=user_id)
            assistance.phone_number = form.cleaned_data['phone_number']
            assistance.save()
            form.save_m2m()  # Save the many-to-many relationships
            return redirect('RoadSideApp:login')
    else:
        form = AssistanceUserCreationForm()
    return render(request, 'create_assistance.html', {'form': form})

@login_required
def fix_service_types(request):
    # Update Electrical Services to Mechanic
    ServiceType.objects.filter(name='Electrical Services').update(name='Mechanic')
    
    # If Mechanic doesn't exist, create it
    ServiceType.objects.get_or_create(name='Mechanic')
    
    # Ensure other basic services exist
    ServiceType.objects.get_or_create(name='Puncture Repair')
    ServiceType.objects.get_or_create(name='Fuel Supply')
    ServiceType.objects.get_or_create(name='Towing')
    
    return redirect('RoadSideApp:index')
