# users/urls.py
from django.urls import path
from .views import *

app_name = "RoadSideApp"

urlpatterns = [
    path("", home, name="home"),
    path("register/assistance/", register_assistance_user, name="register_assistance"),
    path("register/customer/", register_customer_user, name="register_customer"),
    path("login/", login_user, name="login"),
    path("logout/", logout_view, name="logout"),
    path("approve-user/", approve_users, name="approve_users"),
    path("update-service/", update_service, name="update_service"),
    path("view-complaints/", view_complaints, name="view_complaints"),
    path("file-complaint/", file_complaint, name="file_complaint"),
    path("assign-assistance/<int:complaint_id>", assign_assistance, name="assign_assistance"),
    path("view-complaints-assist", view_complaints_assist, name="view_complaints_assist"),
    path("submit-feedback/<int:complaint_id>", submit_feedback, name="submit_feedback"),
    path('fix-assistance/', fix_assistance_services, name='fix_assistance'),
    path('view-feedback/', view_feedback, name='view_feedback'),
    path('fix-service-types/', fix_service_types, name='fix_service_types'),
    path('debug-service-types/', debug_service_types, name='debug_service_types'),
    path("debug-complaints/", debug_complaints, name="debug_complaints")
]
