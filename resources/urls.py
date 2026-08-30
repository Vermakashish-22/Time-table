from django.urls import path

from . import views


urlpatterns = [

    # ROOMS

    path(
        "rooms/",
        views.rooms,
        name="rooms"
    ),

    path(
        "rooms/add/",
        views.add_room,
        name="add_room"
    ),

    path(
        "rooms/<int:room_id>/edit/",
        views.edit_room,
        name="edit_room"
    ),

    path(
        "rooms/upload/",
        views.upload_rooms,
        name="upload_rooms"
    ),

    path(
        "rooms/<int:room_id>/delete/",
        views.delete_room,
        name="delete_room"
    ),

    path(
        "rooms/delete-all/",
        views.delete_all_rooms,
        name="delete_all_rooms"
    ),

    # LABS

    path(
        "labs/",
        views.labs,
        name="labs"
    ),

    path(
        "labs/add/",
        views.add_lab,
        name="add_lab"
    ),

    path(
        "labs/<int:lab_id>/edit/",
        views.edit_lab,
        name="edit_lab"
    ),

    path(
        "labs/upload/",
        views.upload_labs,
        name="upload_labs"
    ),

    path(
        "labs/<int:lab_id>/delete/",
        views.delete_lab,
        name="delete_lab"
    ),

    path(
        "labs/delete-all/",
        views.delete_all_labs,
        name="delete_all_labs"
    ),

    # SUBJECTS

    path(
        "subjects/",
        views.subjects,
        name="subjects"
    ),

    path(
        "subjects/add/",
        views.add_subject,
        name="add_subject"
    ),

    path(
        "subjects/<int:subject_id>/edit/",
        views.edit_subject,
        name="edit_subject"
    ),

    path(
        "subjects/upload/",
        views.upload_subjects,
        name="upload_subjects"
    ),

    path(
        "subjects/<int:subject_id>/delete/",
        views.delete_subject,
        name="delete_subject"
    ),

    path(
        "subjects/delete-all/",
        views.delete_all_subjects,
        name="delete_all_subjects"
    ),

]