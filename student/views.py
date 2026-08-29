from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.shortcuts import get_object_or_404, redirect, render
from teacher.models import AcademicClass, Teacher
from teacher.models import AcademicClass


@login_required
def students(request):

    search = request.GET.get("search", "").strip()

    classes = AcademicClass.objects.order_by("name")

    print("================================")
    print("STUDENTS VIEW DATABASE CHECK")
    print("Classes:", list(classes.values("id", "name", "student_count")))
    print("================================")

    if search:
        classes = classes.filter(
            name__icontains=search
        )

    return render(
        request,
        "student/students.html",
        {
            "classes": classes,
            "search": search,
        }
    )


@login_required
def add_class(request):

    teachers = Teacher.objects.all().order_by("name")

    if request.method == "POST":

        name = request.POST.get("name", "").strip()
        student_count = request.POST.get("student_count", "0").strip()
        cti_id = request.POST.get("cti")

        if not name:
            messages.error(request, "Class name is required.")
            return render(
                request,
                "student/add_class.html",
                {"teachers": teachers}
            )

        try:
            student_count = int(student_count)

            if student_count < 0:
                raise ValueError

        except ValueError:
            messages.error(
                request,
                "Student count must be a valid non-negative number."
            )

            return render(
                request,
                "student/add_class.html",
                {"teachers": teachers}
            )

        if AcademicClass.objects.filter(
            name__iexact=name
        ).exists():

            messages.error(
                request,
                "A class with this name already exists."
            )

            return render(
                request,
                "student/add_class.html",
                {"teachers": teachers}
            )

        # Create class
        academic_class = AcademicClass.objects.create(
            name=name,
            student_count=student_count
        )

        # Assign CTI teacher
        if cti_id:
            try:
                teacher = Teacher.objects.get(id=cti_id)
                teacher.cti_class = academic_class
                teacher.save()
            except Teacher.DoesNotExist:
                pass

        messages.success(
            request,
            "Class added successfully."
        )

        return redirect("students")

    return render(
        request,
        "student/add_class.html",
        {"teachers": teachers}
    )

@login_required
def edit_class(request, class_id):

    academic_class = get_object_or_404(
        AcademicClass,
        id=class_id
    )

    if request.method == "POST":

        name = request.POST.get(
            "name",
            ""
        ).strip()

        student_count = request.POST.get(
            "student_count",
            "0"
        ).strip()

        # -------------------------
        # NAME VALIDATION
        # -------------------------

        if not name:

            messages.error(
                request,
                "Class name is required."
            )

            return render(
                request,
                "student/edit_class.html",
                {
                    "academic_class": academic_class
                }
            )

        # -------------------------
        # STUDENT COUNT
        # -------------------------

        try:

            student_count = int(
                student_count
            )

            if student_count < 0:
                raise ValueError

        except ValueError:

            messages.error(
                request,
                "Student count must be a valid non-negative number."
            )

            return render(
                request,
                "student/edit_class.html",
                {
                    "academic_class": academic_class
                }
            )

        # -------------------------
        # DUPLICATE CHECK
        # -------------------------

        duplicate = AcademicClass.objects.filter(
            name__iexact=name
        ).exclude(
            id=academic_class.id
        ).exists()

        if duplicate:

            messages.error(
                request,
                "Another class with this name already exists."
            )

            return render(
                request,
                "student/edit_class.html",
                {
                    "academic_class": academic_class
                }
            )

        # -------------------------
        # UPDATE
        # -------------------------

        academic_class.name = name
        academic_class.student_count = student_count

        academic_class.save()

        messages.success(
            request,
            "Class updated successfully."
        )

        return redirect("students")

    return render(
        request,
        "student/edit_class.html",
        {
            "academic_class": academic_class
        }
    )


@login_required
def delete_class(request, class_id):

    academic_class = get_object_or_404(
        AcademicClass,
        id=class_id
    )

    if request.method == "POST":

        class_name = academic_class.name

        academic_class.delete()

        messages.success(
            request,
            f"{class_name} deleted successfully."
        )

    return redirect("students")