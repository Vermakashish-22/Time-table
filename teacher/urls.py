from django.urls import path

from . import views


urlpatterns = [

    path(
        "teachers/",
        views.teachers,
        name="teachers"
    ),

    path(
        "teachers/add/",
        views.add_teacher,
        name="add_teacher"
    ),

    path(
        "teachers/<int:teacher_id>/edit/",
        views.edit_teacher,
        name="edit_teacher"
    ),

    path(
        "teachers/<int:teacher_id>/delete/",
        views.delete_teacher,
        name="delete_teacher"
    ),

]