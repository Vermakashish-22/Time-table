from django.contrib.auth.decorators import login_required
from django.shortcuts import render

from teacher.models import Teacher, AcademicClass, Subject
from resources.models import Room

from .models import Timetable


@login_required
def timetables(request):

    teacher_count = Teacher.objects.count()
    class_count = AcademicClass.objects.count()
    subject_count = Subject.objects.count()
    room_count = Room.objects.count()

    timetable_list = Timetable.objects.all().order_by("-created_at")

    setup_complete = (
        teacher_count > 0
        and class_count > 0
        and subject_count > 0
    )

    context = {
        "teacher_count": teacher_count,
        "class_count": class_count,
        "subject_count": subject_count,
        "room_count": room_count,
        "timetable_list": timetable_list,
        "setup_complete": setup_complete,
    }

    return render(
        request,
        "dashboard/timetables.html",
        context
    )