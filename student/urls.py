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
        "upload/", 
        views.upload_classes, 
        name="upload_classes"
    ),


    path(
        "delete/<int:class_id>/",
        views.delete_class,
        name="delete_class"
    ),

    path(
        "students/delete-all/",
        views.delete_all_classes,
        name="delete_all_classes"
    ),

]