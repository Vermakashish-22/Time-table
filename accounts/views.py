from django.contrib import messages
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.decorators import login_required
from django.core.mail import send_mail
from django.shortcuts import get_object_or_404, redirect, render
from django.urls import reverse
from django.conf import settings
from django.contrib.auth.hashers import make_password
from django.core.mail import EmailMultiAlternatives
from django.template.loader import render_to_string
from institutions.models import College
from teacher.models import Subject
from .models import User, PendingUser
from django.db.models import Q
from .models import User
from institutions.models import College
from teacher.views import (teachers,add_teacher,edit_teacher,delete_teacher,)
from resources.views import (rooms,add_room,edit_room,delete_room,labs,add_lab,edit_lab,delete_lab,subjects,add_subject,edit_subject,delete_subject,)


# =========================================================
# SIGNUP
# =========================================================

def signup_view(request):

    if request.user.is_authenticated:
        return redirect("dashboard")

    if request.method == "POST":

        full_name = request.POST.get(
            "full_name",
            ""
        ).strip()

        email = request.POST.get(
            "email",
            ""
        ).strip().lower()

        phone = request.POST.get(
            "phone",
            ""
        ).strip()

        password = request.POST.get(
            "password",
            ""
        )

        confirm_password = request.POST.get(
            "confirm_password",
            ""
        )

        # -----------------------------
        # VALIDATION
        # -----------------------------

        if not full_name:
            return render(
                request,
                "accounts/signup.html",
                {
                    "error": "Please enter your full name."
                }
            )

        if not email:
            return render(
                request,
                "accounts/signup.html",
                {
                    "error": "Please enter your email address."
                }
            )

        if not phone:
            return render(
                request,
                "accounts/signup.html",
                {
                    "error": "Please enter your mobile number."
                }
            )

        if password != confirm_password:
            return render(
                request,
                "accounts/signup.html",
                {
                    "error": "Passwords do not match."
                }
            )

        if len(password) < 6:
            return render(
                request,
                "accounts/signup.html",
                {
                    "error": "Password must contain at least 6 characters."
                }
            )

        # -----------------------------
        # CHECK VERIFIED USERS
        # -----------------------------

        if User.objects.filter(email=email).exists():

            return render(
                request,
                "accounts/signup.html",
                {
                    "error": "An account with this email already exists."
                }
            )

        # -----------------------------
        # CREATE / UPDATE PENDING USER
        # -----------------------------

        college = College.objects.first()

        if not college:
            return render(
                request,
                "accounts/signup.html",
                {
                    "error": "College information has not been configured yet."
                }
            )
        
        pending, created = PendingUser.objects.update_or_create(

            email=email,

            defaults={

                "full_name": full_name,

                "phone": phone,

                "college": college,

                "password_hash": make_password(password),

            }

        )

        # -----------------------------
        # CREATE VERIFICATION URL
        # -----------------------------

        verification_url = request.build_absolute_uri(

            reverse(

                "verify-email",

                kwargs={

                    "token": str(
                        pending.verification_token
                    )

                }

            )

        )

        # -----------------------------
        # SEND EMAIL
        # -----------------------------

        subject = (
            "Verify your Timetable Management System account"
        )

        message = f"""
Hello {full_name},

Thank you for registering with the
Timetable Management System.

Please open the verification link below:

{verification_url}

After opening the page, click the
"Verify My Email" button to complete
your account creation.

Regards,
Timetable Management System
"""

        try:

            send_mail(

                subject,

                message,

                settings.DEFAULT_FROM_EMAIL,

                [email],

                fail_silently=False

            )

        except Exception as e:

            print("EMAIL ERROR:", e)

            return render(

                request,

                "accounts/signup.html",

                {

                    "error":
                    "Unable to send verification email. Please try again."

                }

            )

        return render(

            request,

            "accounts/email_sent.html",

            {

                "email": email

            }

        )

    return render(
        request,
        "accounts/signup.html"
    )

# =========================================================
# EMAIL VERIFICATION
# =========================================================

def verify_email(request, token):

    pending = get_object_or_404(
        PendingUser,
        verification_token=token
    )

    # GET request:
    # Show the verification page with button

    if request.method == "GET":

        return render(

            request,

            "accounts/verification_email.html",

            {

                "pending": pending

            }

        )

    # POST request:
    # User clicked "Verify My Email"

    college = College.objects.first()

    if not college:

        return render(

            request,

            "accounts/email_verification_failed.html",

            {

                "error":
                "College configuration was not found."

            }

        )

    # Safety check

    if User.objects.filter(
        email=pending.email
    ).exists():

        pending.delete()

        return render(

            request,

            "accounts/email_verification_failed.html",

            {

                "error":
                "An account with this email already exists."

            }

        )

    # -----------------------------
    # CREATE THE ACTUAL USER HERE
    # -----------------------------

    user = User(

        username=pending.email,

        email=pending.email,

        first_name=pending.full_name,

        phone=pending.phone,

        college=college,

        role="college_admin",

        email_verified=True

    )

    # Password is already hashed

    user.password = pending.password_hash

    user.save()

    # Remove temporary registration

    pending.delete()

    # Show success page
    # Do NOT redirect to login

    return render(

        request,

        "accounts/account_created.html",

        {

            "email": user.email

        }

    )

# =========================================================
# RESEND VERIFICATION EMAIL
# =========================================================

def resend_verification_email(request):

    if request.method != "POST":
        return redirect("signup")

    email = request.POST.get("email", "").strip().lower()

    if not email:
        return redirect("signup")

    try:
        pending = PendingUser.objects.get(email=email)

    except PendingUser.DoesNotExist:
        return render(
            request,
            "accounts/email_sent.html",
            {
                "email": email,
                "error": "No pending registration was found for this email address.",
            }
        )

    verification_url = request.build_absolute_uri(
        reverse(
            "verify-email",
            kwargs={
                "token": str(pending.verification_token)
            }
        )
    )

    subject = "Verify your Timetable Management System account"

    message = f"""
Hello {pending.full_name},

Here is your verification link for the
Timetable Management System.

Please click the link below to verify your email:

{verification_url}

Regards,
Timetable Management System
"""

    try:
        html_message = render_to_string(
            "accounts/verification_email.html",
            {
                "full_name": pending.full_name,
                "verification_url": verification_url,
            }
        )

        email_message = EmailMultiAlternatives(
            subject=subject,
            body=message,
            from_email=settings.DEFAULT_FROM_EMAIL,
            to=[email],
        )

        email_message.attach_alternative(
            html_message,
            "text/html"
        )

        email_message.send(fail_silently=False)

        return render(
            request,
            "accounts/email_sent.html",
            {
                "email": pending.email,
                "success": "Verification email has been resent successfully.",
            }
        )

    except Exception as e:
        print("RESEND EMAIL ERROR:", e)

        return render(
            request,
            "accounts/email_sent.html",
            {
                "email": pending.email,
                "error": "Unable to resend the verification email. Please try again.",
            }
        )


# =========================================================
# LOGIN
# =========================================================

def login_view(request):

    if request.user.is_authenticated:
        return redirect("dashboard")

    if request.method == "POST":

        email = request.POST.get(
            "email",
            ""
        ).strip().lower()

        password = request.POST.get(
            "password",
            ""
        )

        user = authenticate(
            request,
            username=email,
            password=password,
        )

        # -------------------------------------------------
        # INVALID LOGIN
        # -------------------------------------------------

        if user is None:

            return render(
                request,
                "accounts/login.html",
                {
                    "error": "Invalid email or password.",
                    "entered_email": email,
                },
            )

        # -------------------------------------------------
        # EMAIL NOT VERIFIED
        # -------------------------------------------------

        if not user.email_verified:

            return render(
                request,
                "accounts/login.html",
                {
                    "error": (
                        "Please verify your email address "
                        "before logging in."
                    ),
                    "unverified_email": email,
                    "entered_email": email,
                },
            )

        # -------------------------------------------------
        # LOGIN
        # -------------------------------------------------

        login(request, user)

        messages.success(
            request,
            "Login successful. Welcome back!",
        )

        return redirect("dashboard")

    return render(request, "accounts/login.html")


# =========================================================
# LOGOUT
# =========================================================

def logout_view(request):

    logout(request)

    messages.success(
        request,
        "You have been logged out successfully.",
    )

    return redirect("login")


# =========================================================
# DASHBOARD
# =========================================================

@login_required
def dashboard(request):

    college = request.user.college

    teacher_count = User.objects.filter(
        college=college,
        role="teacher"
    ).count()

    student_count = User.objects.filter(
        college=college,
        role="student"
    ).count()

    # Change this later when you create your Timetable model
    timetable_count = 0

    return render(
        request,
        "dashboard/dashboard.html",
        {
            "teacher_count": teacher_count,
            "student_count": student_count,
            "timetable_count": timetable_count,
        }
    )

@login_required
def timetables(request):
    return render(
        request,
        "dashboard/timetables.html"
    )



@login_required
def students(request):
    return render(
        request,
        "student/students.html"
    )


@login_required
def rooms(request):
    return render(request, "resources/rooms.html")


@login_required
def subjects(request):

    search = request.GET.get(
        "search",
        ""
    ).strip()

    subjects = Subject.objects.select_related(
        "teacher",
        "teacher__department"
    ).order_by("name")

    if search:

        subjects = subjects.filter(
            Q(name__icontains=search)
            |
            Q(code__icontains=search)
        )

    return render(
        request,
        "resources/subjects.html",
        {
            "subjects": subjects,
            "search": search,
        }
    )


@login_required
def labs(request):
    return render(request, "resources/labs.html")


