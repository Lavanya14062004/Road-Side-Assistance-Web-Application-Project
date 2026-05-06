from django.contrib import admin
from django.contrib.auth.admin import UserAdmin
from .models import *

class AssistanceAdmin(admin.ModelAdmin):
    list_display = ('user', 'get_services', 'phone_number', 'get_location')
    list_filter = ('service_type',)
    search_fields = ('user__username', 'user__locations__city', 'phone_number')
    filter_horizontal = ('service_type',)

    def get_services(self, obj):
        return ", ".join([service.name for service in obj.service_type.all()])
    get_services.short_description = 'Services'

    def get_location(self, obj):
        locations = obj.user.locations.all()
        return ", ".join([f"{loc.city}" for loc in locations])
    get_location.short_description = 'Locations'

class CustomUserAdmin(UserAdmin):
    list_display = ('username', 'email', 'is_staff', 'is_active', 'is_assistance', 'is_customer', 'is_admin')
    list_filter = ('is_staff', 'is_active', 'is_assistance', 'is_customer', 'is_admin')
    fieldsets = (
        (None, {'fields': ('username', 'password')}),
        ('Personal info', {'fields': ( 'email', 'phone_number')}),
        ('Permissions', {'fields': ('is_active', 'is_staff', 'is_superuser', 'is_assistance', 'is_customer', 'is_admin', 'groups', 'user_permissions')}),
        ('Important dates', {'fields': ('last_login', 'date_joined')}),
    )
    add_fieldsets = (
        (None, {
            'classes': ('wide',),
            'fields': ('username', 'password1', 'password2', 'is_assistance', 'is_customer', 'is_admin'),
        }),
    )

class ServiceTypeAdmin(admin.ModelAdmin):
    list_display = ('name',)
    search_fields = ('name',)

# Register your models here.
admin.site.register(CustomUser, CustomUserAdmin)
admin.site.register(Assistance, AssistanceAdmin)
admin.site.register(ServiceType, ServiceTypeAdmin)

@admin.register(Complaint)
class ComplaintAdmin(admin.ModelAdmin):
    list_display = ('id', 'cust_user', 'problem_type', 'status', 'created_at')
    list_filter = ('status', 'problem_type')
    search_fields = ('cust_user__username', 'problem_type', 'description')
    readonly_fields = ('created_at',)

class LocationAdmin(admin.ModelAdmin):
    list_display = ('user', 'city', 'area')
    list_filter = ('city',)
    search_fields = ('city', 'area', 'user__username')

admin.site.register(Location, LocationAdmin)