from django.contrib.auth.decorators import login_required
from django.shortcuts import render, get_object_or_404, redirect
from django.contrib import messages
from student.models import AcademicClass
from teacher.models import Teacher, Subject
from resources.models import Room
from django.http import JsonResponse
from .models import Timetable, TimetableEntry, TimeSlot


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


@login_required
def select_class(request):

    classes = AcademicClass.objects.all().order_by("name")

    mode = request.GET.get(
        "mode",
        "automatic"
    )

    context = {
        "classes": classes,
        "mode": mode,
    }

    return render(
        request,
        "dashboard/select_class.html",
        context
    )


@login_required
def timetable_subjects(request, class_id):

    academic_class = get_object_or_404(
        AcademicClass,
        id=class_id
    )

    # Fetch all subjects
    subjects = Subject.objects.all().order_by("name")

    mode = request.GET.get("mode", "automatic")

    # -----------------------------------------
    # HANDLE CONTINUE BUTTON
    # -----------------------------------------
    if request.method == "POST":

        selected_subject_ids = request.POST.getlist("subjects")

        # Make sure at least one subject is selected
        if not selected_subject_ids:
            return render(
                request,
                "dashboard/timetable_subjects.html",
                {
                    "academic_class": academic_class,
                    "subjects": subjects,
                    "mode": mode,
                    "error": "Please select at least one subject."
                }
            )

        # Redirect to the next page
        subject_ids = ",".join(selected_subject_ids)

        return redirect(
            f"/timetables/new/?mode={mode}"
            f"&class_id={academic_class.id}"
            f"&subjects={subject_ids}"
        )

    context = {
        "academic_class": academic_class,
        "subjects": subjects,
        "mode": mode,
    }

    return render(
        request,
        "dashboard/timetable_subjects.html",
        context
    )

@login_required
def new_timetable(request):

    mode = request.GET.get("mode", "manual")

    if request.method == "POST":

        # Get selected class
        class_id = request.POST.get("academic_class")

        # Get selected subjects
        subject_ids = request.POST.getlist("subjects")

        print("================================")
        print("CONTINUE BUTTON CLICKED")
        print("CLASS ID:", class_id)
        print("SUBJECT IDS:", subject_ids)
        print("MODE:", mode)
        print("================================")

        # Validate class
        if not class_id:
            messages.error(
                request,
                "Please select an academic class."
            )

            return redirect(
                f"/timetables/new/?mode={mode}"
            )

        # Validate subjects
        if not subject_ids:
            messages.error(
                request,
                "Please select at least one subject."
            )

            return redirect(
                request.META.get(
                    "HTTP_REFERER",
                    "/timetables/"
                )
            )

        # Save selection temporarily in session
        request.session["timetable_class_id"] = int(class_id)
        request.session["timetable_subject_ids"] = [
            int(subject_id)
            for subject_id in subject_ids
        ]
        request.session["timetable_mode"] = mode

        # For now, redirect to the timetable creation page
        return redirect(
            f"/timetables/new/?mode={mode}&step=3"
        )

    # =========================
    # STEP 3
    # =========================

    if request.GET.get("step") == "3":

        class_id = request.session.get(
            "timetable_class_id"
        )

        subject_ids = request.session.get(
            "timetable_subject_ids",
            []
        )

        if not class_id or not subject_ids:

            messages.error(
                request,
                "Please select a class and subjects first."
            )

            return redirect(
                f"/timetables/select-class/?mode={mode}"
            )

        academic_class = get_object_or_404(
            AcademicClass,
            id=class_id
        )

        subjects = Subject.objects.filter(
            id__in=subject_ids
        ).order_by("name")

        context = {
            "academic_class": academic_class,
            "subjects": subjects,
            "mode": mode,
        }

        return render(
            request,
            "dashboard/new_timetable.html",
            context
        )

    # =========================
    # NORMAL PAGE
    # =========================

    classes = AcademicClass.objects.all().order_by("name")

    context = {
        "classes": classes,
        "mode": mode,
    }

    return render(
        request,
        "dashboard/new_timetable.html",
        context
    )


@login_required
def create_timetable(request, class_id):

    academic_class = get_object_or_404(
        AcademicClass,
        id=class_id
    )

    mode = request.GET.get(
        "mode",
        "automatic"
    )

    # Subjects selected on previous page
    subject_ids = request.GET.getlist("subjects")

    if subject_ids:

        subjects = Subject.objects.filter(
            id__in=subject_ids,
            academic_classes=academic_class
        ).order_by("name")

    else:

        # fallback: show all subjects belonging to class
        subjects = academic_class.subjects.all().order_by("name")

    # Get fixed timetable slots
    time_slots = TimeSlot.objects.all().order_by(
        "day",
        "period_number"
    )

    # Days
    days = [
        "Monday",
        "Tuesday",
        "Wednesday",
        "Thursday",
        "Friday"
    ]

    # Period numbers
    periods = list(
        time_slots
        .filter(is_lunch=False)
        .values_list(
            "period_number",
            flat=True
        )
        .distinct()
        .order_by("period_number")
    )

    context = {
        "academic_class": academic_class,
        "subjects": subjects,
        "mode": mode,
        "time_slots": time_slots,
        "days": days,
        "periods": periods,
    }

    return render(
        request,
        "dashboard/create_timetable.html",
        context
    )


@login_required
def save_timetable(request):

    if request.method != "POST":
        return JsonResponse(
            {
                "success": False,
                "message": "Invalid request method."
            },
            status=405
        )

    try:

        data = json.loads(
            request.body
        )

        class_id = data.get(
            "class_id"
        )

        timetable_name = data.get(
            "name",
            "Weekly Timetable"
        )

        entries = data.get(
            "entries",
            []
        )

        if not class_id:

            return JsonResponse(
                {
                    "success": False,
                    "message": "Academic class is required."
                },
                status=400
            )

        academic_class = get_object_or_404(
            AcademicClass,
            id=class_id
        )

        if not entries:

            return JsonResponse(
                {
                    "success": False,
                    "message": "No timetable entries were provided."
                },
                status=400
            )

        # Create timetable
        timetable = Timetable.objects.create(
            name=timetable_name,
            academic_session="2026-27",
            academic_class=academic_class
        )

        # Create timetable entries
        for entry in entries:

            day = entry.get(
                "day"
            )

            period_number = entry.get(
                "period"
            )

            subject_id = entry.get(
                "subject"
            )

            if not day or not period_number or not subject_id:
                continue

            time_slot = TimeSlot.objects.filter(
                day=day,
                period_number=period_number
            ).first()

            subject = Subject.objects.filter(
                id=subject_id
            ).first()

            if not time_slot or not subject:
                continue

            TimetableEntry.objects.create(

                timetable=timetable,

                time_slot=time_slot,

                subject=subject,

                is_lunch=False
            )

        return JsonResponse(
            {
                "success": True,
                "message": "Timetable saved successfully.",
                "timetable_id": timetable.id
            }
        )

    except Exception as e:

        return JsonResponse(
            {
                "success": False,
                "message": str(e)
            },
            status=500
        )