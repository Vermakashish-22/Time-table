from django.urls import path

from . import views


urlpatterns = [

    path(
        "",
        views.students,
        name="students"
    ),

    path(
        "add/",
        views.add_class,
        name="add_class"
    ),

    path(
        "edit/<int:class_id>/",
        views.edit_class,
        name="edit_class"
    ),

    path(
        "delete/<int:class_id>/",
        views.delete_class,
        name="delete_class"
    ),

]