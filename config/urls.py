from django.contrib import admin
from django.urls import include, path

urlpatterns = [
    path("admin/", admin.site.urls),

    path(
        "",
        include("accounts.urls")
    ),
    path(
        "",
        include("teacher.urls")
    ),

    path(
        "",
        include("resources.urls")
    ),

    path(
        "students/",
        include("student.urls")
    ),

    path(
        "timetables/", 
        include("timetable.urls")
    ),

]