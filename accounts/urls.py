from django.urls import path
from . import views

urlpatterns = [

    path(
        "signup/",
        views.signup_view,
        name="signup"
    ),

    path(
        "verify-email/<uuid:token>/",
        views.verify_email,
        name="verify-email"
    ),

    path(
    "resend-verification/",
    views.resend_verification_email,
    name="resend-verification",
),

    path(
        "login/",
        views.login_view,
        name="login"
    ),

    path(
        "logout/",
        views.logout_view,
        name="logout"
    ),

    # Dashboard
    path(
        "dashboard/",
        views.dashboard,
        name="dashboard"
    ),

    # Timetables
    path(
        "timetables/",
        views.timetables,
        name="timetables"
    ),

    path(
        "students/",
        views.students,
        name="students"
    )


]