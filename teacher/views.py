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

    subjects = Subject.objects.all().order_by("name")
    departments = Department.objects.all().order_by("name")
    classes = AcademicClass.objects.all().order_by("name")

    if request.method == "POST":

        name = request.POST.get("name", "").strip()
        email = request.POST.get("email", "").strip()
        designation = request.POST.get("designation", "").strip()
        department_id = request.POST.get("department")
        cti_class_id = request.POST.get("cti_class")

        selected_subjects = request.POST.getlist("subjects")

        if not name or not email or not designation:
            messages.error(
                request,
                "Teacher name, email and designation are required."
            )

            return render(
                request,
                "teacher/add_teacher.html",
                {
                    "subjects": subjects,
                    "departments": departments,
                    "classes": classes,
                }
            )

        if not department_id:
            messages.error(
                request,
                "Please select a department."
            )

            return render(
                request,
                "teacher/add_teacher.html",
                {
                    "subjects": subjects,
                    "departments": departments,
                    "classes": classes,
                }
            )

        if Teacher.objects.filter(email__iexact=email).exists():
            messages.error(
                request,
                "A teacher with this email already exists."
            )

            return render(
                request,
                "teacher/add_teacher.html",
                {
                    "subjects": subjects,
                    "departments": departments,
                    "classes": classes,
                }
            )

        teacher = Teacher.objects.create(
            name=name,
            email=email,
            designation=designation,
            department_id=department_id,
            cti_class_id=cti_class_id or None,
        )

        # Assign selected subjects
        if selected_subjects:
            teacher.subjects.set(selected_subjects)

        messages.success(
            request,
            "Teacher added successfully."
        )

        return redirect("teachers")

    return render(
        request,
        "teacher/add_teacher.html",
        {
            "subjects": subjects,
            "departments": departments,
            "classes": classes,
        }
    )


@login_required
def edit_teacher(request, teacher_id):

    teacher = get_object_or_404(
        Teacher,
        id=teacher_id
    )

    subjects = Subject.objects.all().order_by("name")
    departments = Department.objects.all().order_by("name")
    classes = AcademicClass.objects.all().order_by("name")

    if request.method == "POST":

        name = request.POST.get("name", "").strip()
        email = request.POST.get("email", "").strip()
        designation = request.POST.get("designation", "").strip()
        department_id = request.POST.get("department")
        cti_class_id = request.POST.get("cti_class")

        selected_subjects = request.POST.getlist("subjects")

        if not name or not email or not designation:
            messages.error(
                request,
                "Teacher name, email and designation are required."
            )

            return render(
                request,
                "dashboard/edit_teacher.html",
                {
                    "teacher": teacher,
                    "subjects": subjects,
                    "departments": departments,
                    "classes": classes,
                }
            )

        if not department_id:
            messages.error(
                request,
                "Please select a department."
            )

            return render(
                request,
                "dashboard/edit_teacher.html",
                {
                    "teacher": teacher,
                    "subjects": subjects,
                    "departments": departments,
                    "classes": classes,
                }
            )

        duplicate = Teacher.objects.filter(
            email__iexact=email
        ).exclude(
            id=teacher.id
        ).exists()

        if duplicate:
            messages.error(
                request,
                "Another teacher with this email already exists."
            )

            return render(
                request,
                "dashboard/edit_teacher.html",
                {
                    "teacher": teacher,
                    "subjects": subjects,
                    "departments": departments,
                    "classes": classes,
                }
            )

        teacher.name = name
        teacher.email = email
        teacher.designation = designation
        teacher.department_id = department_id
        teacher.cti_class_id = cti_class_id or None

        teacher.save()

        # Update subjects
        teacher.subjects.set(selected_subjects)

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
            "subjects": subjects,
            "departments": departments,
            "classes": classes,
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


