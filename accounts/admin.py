from django.contrib import admin
from django.contrib.auth.admin import UserAdmin

from .models import User


@admin.register(User)
class CustomUserAdmin(UserAdmin):

    list_display = (
        'email',
        'first_name',
        'college',
        'department',
        'role',
        'phone',
    )

    list_filter = (
        'college',
        'department',
        'role',
    )

    search_fields = (
        'email',
        'first_name',
        'last_name',
        'phone',
    )