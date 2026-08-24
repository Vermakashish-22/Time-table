from django.contrib import admin

from .models import Room, Lab


@admin.register(Room)
class RoomAdmin(admin.ModelAdmin):

    list_display = (
        "name",
        "capacity",
        "location",
        "is_available",
    )

    search_fields = (
        "name",
        "location",
    )

    list_filter = (
        "is_available",
    )


@admin.register(Lab)
class LabAdmin(admin.ModelAdmin):

    list_display = (
        "name",
        "capacity",
        "location",
        "is_available",
    )

    search_fields = (
        "name",
        "location",
        "equipment",
    )

    list_filter = (
        "is_available",
    )