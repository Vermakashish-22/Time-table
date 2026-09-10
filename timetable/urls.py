from django.urls import path
from . import views

urlpatterns = [

    path(
        "",
        views.timetables,
        name="timetables"
    ),

    path(
        "subjects/<int:class_id>/",
        views.timetable_subjects,
        name="timetable_subjects"
    ),

    path(
        "select-class/",
        views.select_class,
        name="select_class"
    ),

    path(
        "new/",
        views.new_timetable,
        name="new_timetable"
    ),

    path(
        "create/<int:class_id>/",
        views.create_timetable,
        name="create_timetable"
    ),

    # NEW
    path(
        "save/",
        views.save_timetable,
        name="save_timetable"
    ),
]