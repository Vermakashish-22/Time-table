from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.db.models import Q
from django.shortcuts import get_object_or_404, redirect, render
from institutions.models import Department
from .models import Teacher, Subject, AcademicClass

@login_required
def teachers(request):

    search = request.GET.get("search", "").strip()

    teachers = Teacher.objects.prefetch_related(
        "subjects"
    ).select_related(
        "cti_class"
    )

    if search:

        teachers = teachers.filter(
            Q(name__icontains=search)
            |
            Q(email__icontains=search)
            |
            Q(designation__icontains=search)
            |
            Q(subjects__name__icontains=search)
            |
            Q(subjects__code__icontains=search)
            |
            Q(cti_class__name__icontains=search)
        ).distinct()

    context = {
        "teachers": teachers,
        "search": search,
    }

    return render(
        request,
        "dashboard/teachers.html",
        context
    )

@login_required
def add_teacher(request):

    departments = Department.objects.all().order_by("name")

    if request.method == "POST":

        name = request.POST.get("name", "").strip()
        email = request.POST.get("email", "").strip().lower()
        designation = request.POST.get("designation", "").strip()
        department_id = request.POST.get("department")

        if not name:
            messages.error(request, "Teacher name is required.")

            return render(
                request,
                "dashboard/add_teacher.html",
                {
                    "departments": departments
                }
            )

        if not email:
            messages.error(request, "Teacher email is required.")

            return render(
                request,
                "dashboard/add_teacher.html",
                {
                    "departments": departments
                }
            )

        department = None

        if department_id:

            department = get_object_or_404(
                Department,
                id=department_id
            )

        Teacher.objects.create(
            name=name,
            email=email,
            designation=designation,
            department=department
        )

        messages.success(
            request,
            "Teacher added successfully."
        )

        return redirect("teachers")

    return render(
        request,
        "dashboard/add_teacher.html",
        {
            "departments": departments
        }
    )


@login_required
def edit_teacher(request, teacher_id):

    teacher = get_object_or_404(
        Teacher,
        id=teacher_id
    )

    departments = Department.objects.all().order_by("name")

    if request.method == "POST":

        name = request.POST.get("name", "").strip()
        email = request.POST.get("email", "").strip().lower()
        designation = request.POST.get("designation", "").strip()
        department_id = request.POST.get("department")


        department = None

        if department_id:

            department = get_object_or_404(
                Department,
                id=department_id
            )


        teacher.name = name
        teacher.email = email
        teacher.designation = designation
        teacher.department = department

        teacher.save()


        messages.success(
            request,
            "Teacher updated successfully."
        )

        return redirect("teachers")


    return render(
        request,
        "dashboard/edit_teacher.html",
        {
            "teacher": teacher,
            "departments": departments
        }
    )


@login_required
def delete_teacher(request, teacher_id):

    if request.method != "POST":
        return redirect("teachers")

    teacher = get_object_or_404(
        Teacher,
        id=teacher_id
    )

    teacher_name = teacher.name

    teacher.delete()

    messages.success(
        request,
        f"{teacher_name} has been deleted successfully."
    )

    return redirect("teachers")


