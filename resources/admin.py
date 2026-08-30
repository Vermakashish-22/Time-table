from django.contrib import admin

from .models import Room, Lab


@admin.register(Room)
class RoomAdmin(admin.ModelAdmin):

    list_display = (
        "name",
        "capacity",
        "floor",
        "is_available",
        "allotted_to",
    )

    search_fields = (
        "name",
        "floor",
    )

    list_filter = (
        "is_available",
        "floor",
    )



@admin.register(Lab)
class LabAdmin(admin.ModelAdmin):

    list_display = (
        "name",
        "lab_no",
        "capacity",
        "floor",
        "available",
    )

    search_fields = (
        "name",
        "lab_no",
    )

    list_filter = (
        "available",
        "floor",
    )