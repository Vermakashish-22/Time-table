from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.db.models import Q
from django.shortcuts import get_object_or_404, redirect, render

from teacher.views import teachers

from .models import Room, Lab
from teacher.models import Subject, Teacher

@login_required
def rooms(request):

    search = request.GET.get(
        "search",
        ""
    ).strip()

    rooms = Room.objects.all().order_by(
        "name"
    )

    if search:

        rooms = rooms.filter(
            Q(name__icontains=search)
            |
            Q(location__icontains=search)
        )

    return render(
        request,
        "resources/rooms.html",
        {
            "rooms": rooms,
            "search": search,
        }
    )

@login_required
def add_room(request):

    if request.method == "POST":

        name = request.POST.get(
            "name",
            ""
        ).strip()

        capacity = request.POST.get(
            "capacity",
            "0"
        )

        location = request.POST.get(
            "location",
            ""
        ).strip()

        status = request.POST.get(
            "status",
            "available"
        )

        allotted_to = request.POST.get(
            "allotted_to",
            ""
        ).strip()


        if not name:

            messages.error(
                request,
                "Room name is required."
            )

            return render(
                request,
                "resources/add_room.html"
            )


        if Room.objects.filter(
            name__iexact=name
        ).exists():

            messages.error(
                request,
                "A room with this name already exists."
            )

            return render(
                request,
                "resources/add_room.html"
            )


        # If room is available,
        # there should be no class assigned.

        if status == "available":

            allotted_to = ""

            is_available = True

        else:

            is_available = False

            if not allotted_to:

                messages.error(
                    request,
                    "Please enter the class to which this room has been allotted."
                )

                return render(
                    request,
                    "resources/add_room.html"
                )


        Room.objects.create(

            name=name,

            capacity=capacity,

            location=location,

            is_available=is_available,

            allotted_to=allotted_to,

        )


        messages.success(
            request,
            "Room added successfully."
        )

        return redirect("rooms")


    return render(
        request,
        "resources/add_room.html"
    )


@login_required
def edit_room(request, room_id):

    room = get_object_or_404(Room, id=room_id)

    if request.method == "POST":

        print("\n========== EDIT ROOM POST ==========")
        print("POST DATA:", request.POST)

        name = request.POST.get("name", "").strip()
        capacity = request.POST.get("capacity", "0").strip()
        location = request.POST.get("location", "").strip()

        status = request.POST.get("status", "")
        allotted_to = request.POST.get("allotted_to", "").strip()

        print("STATUS =", repr(status))
        print("ALLOTTED TO =", repr(allotted_to))

        if not name:
            messages.error(request, "Room name is required.")
            return render(
                request,
                "resources/edit_room.html",
                {"room": room}
            )

        duplicate = Room.objects.filter(
            name__iexact=name
        ).exclude(
            id=room.id
        ).exists()

        if duplicate:
            messages.error(
                request,
                "Another room with this name already exists."
            )

            return render(
                request,
                "resources/edit_room.html",
                {"room": room}
            )

        if status == "allotted":

            if not allotted_to:
                messages.error(
                    request,
                    "Please enter the class to which this room has been allotted."
                )

                return render(
                    request,
                    "resources/edit_room.html",
                    {"room": room}
                )

            room.is_available = False
            room.allotted_to = allotted_to

        else:

            room.is_available = True
            room.allotted_to = None

        room.name = name
        room.capacity = int(capacity or 0)
        room.location = location

        room.save()

        print("========== AFTER SAVE ==========")
        print("is_available =", room.is_available)
        print("allotted_to =", repr(room.allotted_to))

        messages.success(
            request,
            "Room updated successfully."
        )

        return redirect("rooms")

    return render(
        request,
        "resources/edit_room.html",
        {
            "room": room
        }
    )


@login_required
def delete_room(request, room_id):

    if request.method != "POST":
        return redirect("rooms")

    room = get_object_or_404(
        Room,
        id=room_id
    )

    room_name = room.name

    room.delete()

    messages.success(
        request,
        f"{room_name} has been deleted successfully."
    )

    return redirect("rooms")

@login_required
def labs(request):

    search = request.GET.get(
        "search",
        ""
    ).strip()

    labs = Lab.objects.all().order_by(
        "name"
    )

    if search:

        labs = labs.filter(
            Q(name__icontains=search)
            |
            Q(location__icontains=search)
            |
            Q(equipment__icontains=search)
        )

    return render(
        request,
        "resources/labs.html",
        {
            "labs": labs,
            "search": search,
        }
    )

@login_required
def add_lab(request):

    if request.method == "POST":

        name = request.POST.get(
            "name",
            ""
        ).strip()

        capacity = request.POST.get(
            "capacity",
            "0"
        )

        location = request.POST.get(
            "location",
            ""
        ).strip()

        equipment = request.POST.get(
            "equipment",
            ""
        ).strip()

        is_available = (
            request.POST.get("is_available")
            == "on"
        )

        if not name:

            messages.error(
                request,
                "Lab name is required."
            )

            return render(
                request,
                "resources/add_lab.html"
            )

        if Lab.objects.filter(
            name__iexact=name
        ).exists():

            messages.error(
                request,
                "A lab with this name already exists."
            )

            return render(
                request,
                "resources/add_lab.html"
            )

        Lab.objects.create(
            name=name,
            capacity=capacity,
            location=location,
            equipment=equipment,
            is_available=is_available,
        )

        messages.success(
            request,
            "Lab added successfully."
        )

        return redirect("labs")

    return render(
        request,
        "resources/add_lab.html"
    )

@login_required
def edit_lab(request, lab_id):

    lab = get_object_or_404(
        Lab,
        id=lab_id
    )

    if request.method == "POST":

        name = request.POST.get(
            "name",
            ""
        ).strip()

        capacity = request.POST.get(
            "capacity",
            "0"
        )

        location = request.POST.get(
            "location",
            ""
        ).strip()

        equipment = request.POST.get(
            "equipment",
            ""
        ).strip()

        is_available = (
            request.POST.get("is_available")
            == "on"
        )

        if not name:

            messages.error(
                request,
                "Lab name is required."
            )

            return render(
                request,
                "resources/edit_lab.html",
                {
                    "lab": lab,
                }
            )

        duplicate = Lab.objects.filter(
            name__iexact=name
        ).exclude(
            id=lab.id
        ).exists()

        if duplicate:

            messages.error(
                request,
                "Another lab with this name already exists."
            )

            return render(
                request,
                "resources/edit_lab.html",
                {
                    "lab": lab,
                }
            )

        lab.name = name
        lab.capacity = capacity
        lab.location = location
        lab.equipment = equipment
        lab.is_available = is_available

        lab.save()

        messages.success(
            request,
            "Lab updated successfully."
        )

        return redirect("labs")

    return render(
        request,
        "resources/edit_lab.html",
        {
            "lab": lab,
        }
    )

@login_required
def delete_lab(request, lab_id):

    if request.method != "POST":
        return redirect("labs")

    lab = get_object_or_404(
        Lab,
        id=lab_id
    )

    lab_name = lab.name

    lab.delete()

    messages.success(
        request,
        f"{lab_name} has been deleted successfully."
    )

    return redirect("labs")



@login_required
def subjects(request):

    subjects = Subject.objects.select_related(
        "teacher",
        "teacher__department"
    ).order_by("name")

    return render(
        request,
        "resources/subjects.html",
        {
            "subjects": subjects
        }
    )



@login_required
def add_subject(request):

    teachers = Teacher.objects.select_related(
        "department"
    ).order_by("name")

    if request.method == "POST":

        name = request.POST.get(
            "name",
            ""
        ).strip()

        code = request.POST.get(
            "code",
            ""
        ).strip().upper()

        teacher_id = request.POST.get(
            "teacher"
        )

        if not name or not code:

            messages.error(
                request,
                "Subject name and subject code are required."
            )

            return render(
                request,
                "resources/add_subject.html",
                {
                    "teachers": teachers,
                }
            )

        if Subject.objects.filter(
            code__iexact=code
        ).exists():

            messages.error(
                request,
                "A subject with this code already exists."
            )

            return render(
                request,
                "resources/add_subject.html",
                {
                    "teachers": teachers,
                }
            )

        subject = Subject.objects.create(
            name=name,
            code=code,
            teacher_id=teacher_id or None,
        )

        messages.success(
            request,
            "Subject added successfully."
        )

        return redirect("subjects")

    return render(
        request,
        "resources/add_subject.html",
        {
            "teachers": teachers,
        }
    )


@login_required
def edit_subject(request, subject_id):

    subject = get_object_or_404(
        Subject,
        id=subject_id
    )

    teachers = Teacher.objects.select_related(
        "department"
    ).order_by("name")

    if request.method == "POST":

        name = request.POST.get(
            "name",
            ""
        ).strip()

        code = request.POST.get(
            "code",
            ""
        ).strip().upper()

        teacher_id = request.POST.get(
            "teacher"
        )

        if not name or not code:

            messages.error(
                request,
                "Subject name and subject code are required."
            )

            return render(
                request,
                "resources/edit_subject.html",
                {
                    "subject": subject,
                    "teachers": teachers,
                }
            )

        duplicate = Subject.objects.filter(
            code__iexact=code
        ).exclude(
            id=subject.id
        ).exists()

        if duplicate:

            messages.error(
                request,
                "Another subject with this code already exists."
            )

            return render(
                request,
                "resources/edit_subject.html",
                {
                    "subject": subject,
                    "teachers": teachers,
                }
            )

        subject.name = name
        subject.code = code

        if teacher_id:
            subject.teacher_id = teacher_id
        else:
            subject.teacher = None

        subject.save()

        messages.success(
            request,
            "Subject updated successfully."
        )

        return redirect("subjects")

    return render(
        request,
        "resources/edit_subject.html",
        {
            "subject": subject,
            "teachers": teachers,
        }
    )

@login_required
def delete_subject(request, subject_id):

    if request.method != "POST":
        return redirect("subjects")

    subject = get_object_or_404(
        Subject,
        id=subject_id
    )

    subject_name = subject.name

    subject.delete()

    messages.success(
        request,
        f"{subject_name} has been deleted successfully."
    )

    return redirect("subjects")