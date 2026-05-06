# users/forms.py
from django import forms # pyright: ignore[reportMissingModuleSource]
from django.contrib.auth.forms import UserCreationForm
from .models import *
from django.contrib.auth import authenticate
import re

# Registration Form for Assistance User
class AssistanceUserRegisterForm(UserCreationForm):

    username = forms.CharField(
        max_length=150,
        required=True,
        widget=forms.TextInput(attrs={'class': 'form-control','placeholder': 'Enter username'})
    )

    first_name = forms.CharField(
        max_length=150,
        required=True,
        widget=forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Enter first name'})
    )

    last_name = forms.CharField(
        max_length=150,
        required=True,
        widget=forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Enter last name'})
    )
    phone_number = forms.CharField(
        max_length=15,
        widget=forms.TextInput(attrs={'placeholder': 'Enter your phone number'}),
        help_text='Enter a valid phone number'
    )
    
    email = forms.EmailField(
        max_length=254,
        widget=forms.EmailInput(attrs={'placeholder': 'Enter your email'}),
        help_text='Enter a valid email address'
    )
    
    password1 = forms.CharField(
        widget=forms.PasswordInput(attrs={
            'class': 'form-control',
            'placeholder': 'Enter password'
        })
    )

    password2 = forms.CharField(
        widget=forms.PasswordInput(attrs={
            'class': 'form-control',
            'placeholder': 'Confirm password'
        })
    )
    
    class Meta:
        model = CustomUser
        fields = ['username', 'first_name', 'last_name', 'phone_number', 'email', 'password1', 'password2']

    def save(self, commit=True):
        user = super().save(commit=False)
        user.is_assistance = True  # Set role as Assistance User
        if commit:
            user.save()
        return user

    def clean_password1(self):
        password = self.cleaned_data.get('password1')
        if len(password) < 8:
            raise forms.ValidationError("Password must be at least 8 characters long.")
        if not re.search(r'[A-Z]', password):
            raise forms.ValidationError("Password must contain at least one uppercase letter.")
        if not re.search(r'[a-z]', password):
            raise forms.ValidationError("Password must contain at least one lowercase letter.")
        if not re.search(r'\d', password):
            raise forms.ValidationError("Password must contain at least one number.")
        if not re.search(r'[!@#$%^&*]', password):
            raise forms.ValidationError("Password must contain at least one special character (!@#$%^&*).")
        return password

# Registration Form for Customer User
class CustomerUserRegisterForm(UserCreationForm):
    username = forms.CharField(
        max_length=150,
        required=True,
        widget=forms.TextInput(attrs={'class': 'form-control','placeholder': 'Enter username'}),
        help_text='Enter any username you want'
    )
    
    first_name = forms.CharField(
    max_length=150,
    required=True,
    widget=forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Enter first name'})
    )

    last_name = forms.CharField(
        max_length=150,
        required=True,
        widget=forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Enter last name'})
    )

    password1 = forms.CharField(
    widget=forms.PasswordInput(attrs={
        'class': 'form-control',
        'placeholder': 'Enter password'
    })
    )

    password2 = forms.CharField(
        widget=forms.PasswordInput(attrs={
            'class': 'form-control',
            'placeholder': 'Confirm password'
        })
    )
    class Meta:
        model = CustomUser
        fields = ['username', 'first_name', 'last_name', 'email', 'password1', 'password2']
        
    def clean_username(self):
        username = self.cleaned_data.get('username')
        if CustomUser.objects.filter(username=username).exists():
            raise forms.ValidationError("This username is already taken.")
        return username

    def save(self, commit=True):
        user = super().save(commit=False)
        user.is_customer = True
        if commit:
            user.save()
        return user

    def clean_password1(self):
        password = self.cleaned_data.get('password1')
        if len(password) < 8:
            raise forms.ValidationError("Password must be at least 8 characters long.")
        if not re.search(r'[A-Z]', password):
            raise forms.ValidationError("Password must contain at least one uppercase letter.")
        if not re.search(r'[a-z]', password):
            raise forms.ValidationError("Password must contain at least one lowercase letter.")
        if not re.search(r'\d', password):
            raise forms.ValidationError("Password must contain at least one number.")
        if not re.search(r'[!@#$%^&*]', password):
            raise forms.ValidationError("Password must contain at least one special character (!@#$%^&*).")
        return password

# Location Form
class LocationForm(forms.ModelForm):
    phone_number = forms.CharField(
        max_length=15,
        widget=forms.TextInput(attrs={'placeholder': 'Enter your phone number'}),
        help_text='Enter a valid phone number'
    )
    city = forms.CharField(
        max_length=100,
        widget=forms.TextInput(attrs={'placeholder': 'Enter your city'}),
        help_text='Enter your city'
    )
    area = forms.CharField(
        max_length=100,
        widget=forms.TextInput(attrs={'placeholder': 'Enter your area'}),
        help_text='Enter your area'
    )
    
    class Meta:
        model = Location
        fields = ['phone_number', 'city', 'area']

class ComplaintForm(forms.ModelForm):
    class Meta:
        model = Complaint
        fields = ['problem_type', 'description', 'city', 'area', 'address', 'phone_number']
        widgets = {
            'description': forms.Textarea(attrs={'rows': 4}),
            'address': forms.Textarea(attrs={'rows': 3}),
        }

class CustomAuthenticationForm(forms.Form):
    username = forms.CharField(max_length=150)
    password = forms.CharField(widget=forms.PasswordInput)

    def clean(self):
        cleaned_data = super().clean()
        username = cleaned_data.get("username")
        password = cleaned_data.get("password")
        
        # Custom authentication logic if needed
        user = authenticate(username=username, password=password)
        if user is None:
            raise forms.ValidationError("Invalid username or password")
        return cleaned_data
    

class AssistanceUserCreationForm(forms.ModelForm):
    service_type = forms.ModelMultipleChoiceField(
        queryset=ServiceType.objects.all(),
        widget=forms.CheckboxSelectMultiple
    )
    about_service = forms.CharField(widget=forms.Textarea)
    phone_number = forms.CharField(max_length=15, widget=forms.TextInput(attrs={'class': 'form-control'}))

    class Meta:
        model = Assistance
        fields = ['service_type', 'about_service', 'phone_number']

    def save(self, commit=True):
        assistance = super().save(commit=False)
        if commit:
            assistance.save()
            self.save_m2m()
        return assistance

class AssistanceServiceUpdateForm(forms.ModelForm):
    service_type = forms.ModelMultipleChoiceField(
        queryset=ServiceType.objects.all(),
        required=True,
        widget=forms.CheckboxSelectMultiple,
        help_text='Select one or more services you can provide'
    )
    about_service = forms.CharField(
        widget=forms.Textarea(attrs={'rows': 4}),
        required=True,
        help_text='Describe your services'
    )
    phone_number = forms.CharField(
        max_length=15,
        required=True,
        widget=forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Enter your contact number'}),
        help_text='Enter your contact number'
    )
    city = forms.CharField(
        max_length=100,
        required=True,
        widget=forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Enter your city'}),
        help_text='Enter your city'
    )
    area = forms.CharField(
        max_length=100,
        required=True,
        widget=forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Enter your area'}),
        help_text='Enter your area'
    )

    class Meta:
        model = Assistance
        fields = ['service_type', 'about_service', 'phone_number', 'city', 'area']

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        if self.instance and self.instance.user:
            # Get the user's location
            location = Location.objects.filter(user=self.instance.user).first()
            if location:
                self.fields['phone_number'].initial = location.phone_number
                self.fields['city'].initial = location.city
                self.fields['area'].initial = location.area
            else:
                # If no location exists, try to get phone number from user model
                self.fields['phone_number'].initial = self.instance.user.phone_number

    def save(self, commit=True):
        assistance = super().save(commit=False)
        if commit:
            assistance.save()
            self.save_m2m()  # Save many-to-many relations

            # Update or create location
            location_data = {
                'phone_number': self.cleaned_data['phone_number'],
                'city': self.cleaned_data['city'],
                'area': self.cleaned_data['area']
            }
            
            # Update user's phone number
            assistance.user.phone_number = location_data['phone_number']
            assistance.user.save()
            
            # Update or create location
            location, created = Location.objects.get_or_create(
                user=assistance.user,
                defaults=location_data
            )
            
            if not created:
                for key, value in location_data.items():
                    setattr(location, key, value)
                location.save()

        return assistance
