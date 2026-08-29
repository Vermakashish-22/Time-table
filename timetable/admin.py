from django.contrib import admin

from .models import Timetable


@admin.register(Timetable)
class TimetableAdmin(admin.ModelAdmin):

    list_display = (
        "name",
        "academic_session",
        "created_at",
    )

    search_fields = (
        "name",
        "academic_session",
    )