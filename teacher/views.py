from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.db.models import Q
from django.shortcuts import get_object_or_404, redirect, render
from institutions.models import Department
from .models import Teacher, Subject, AcademicClass
import pandas as pd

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
        "teacher/teachers.html",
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
                "teacher/edit_teacher.html",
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
                "teacher/edit_teacher.html",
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
                "teacher/edit_teacher.html",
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
        "teacher/edit_teacher.html",
        {
            "teacher": teacher,
            "subjects": subjects,
            "departments": departments,
            "classes": classes,
        }
    )


@login_required
def upload_teachers(request):

    if request.method != "POST":
        return redirect("teachers")

    uploaded_file = request.FILES.get("file")

    if not uploaded_file:
        messages.error(
            request,
            "Please select a teacher Excel or CSV file."
        )
        return redirect("teachers")

    try:
        # -----------------------------
        # READ FILE
        # -----------------------------

        if uploaded_file.name.lower().endswith(".csv"):
            df = pd.read_csv(uploaded_file)

        elif uploaded_file.name.lower().endswith(
            (".xlsx", ".xls")
        ):
            df = pd.read_excel(uploaded_file)

        else:
            messages.error(
                request,
                "Only CSV, XLS or XLSX files are allowed."
            )
            return redirect("teachers")


        # -----------------------------
        # NORMALIZE COLUMN NAMES
        # -----------------------------

        df.columns = [
            str(column).strip().upper()
            for column in df.columns
        ]

        required_columns = [
            "NAME",
            "EMAIL",
            "DESIGNATION",
            "DEPARTMENT",
            "SUBJECTS",
            "CTI",
        ]

        missing_columns = [
            column
            for column in required_columns
            if column not in df.columns
        ]

        if missing_columns:

            messages.error(
                request,
                "Missing columns: "
                + ", ".join(missing_columns)
            )

            return redirect("teachers")


        # -----------------------------
        # IMPORT
        # -----------------------------

        imported = 0
        skipped = 0
        errors = []


        for index, row in df.iterrows():

            excel_row = index + 2

            # Safely read values
            name = str(row.get("NAME", "")).strip()
            email = str(row.get("EMAIL", "")).strip()
            designation = str(
                row.get("DESIGNATION", "")
            ).strip()

            department_name = str(
                row.get("DEPARTMENT", "")
            ).strip()

            subjects_value = str(
                row.get("SUBJECTS", "")
            ).strip()

            cti_name = str(
                row.get("CTI", "")
            ).strip()


            # Convert NaN to empty
            if name.lower() == "nan":
                name = ""

            if email.lower() == "nan":
                email = ""

            if designation.lower() == "nan":
                designation = ""

            if department_name.lower() == "nan":
                department_name = ""

            if subjects_value.lower() == "nan":
                subjects_value = ""

            if cti_name.lower() == "nan":
                cti_name = ""


            # -----------------------------
            # NAME REQUIRED
            # -----------------------------

            if not name:

                skipped += 1

                errors.append(
                    f"Row {excel_row}: Teacher name is missing."
                )

                continue


            # -----------------------------
            # EMAIL REQUIRED
            # -----------------------------

            if not email:

                skipped += 1

                errors.append(
                    f"Row {excel_row}: Email is missing."
                )

                continue


            # -----------------------------
            # FIND / CREATE TEACHER
            # -----------------------------

            teacher = Teacher.objects.filter(
                email__iexact=email
            ).first()


            if teacher:

                teacher.name = name
                teacher.designation = designation

            else:

                teacher = Teacher(
                    name=name,
                    email=email,
                    designation=designation,
                )


            # -----------------------------
            # DEPARTMENT
            # -----------------------------

            if department_name:

                department = Department.objects.filter(
                    name__iexact=department_name
                ).first()

                if department:

                    teacher.department = department

                else:

                    errors.append(
                        f"Row {excel_row}: "
                        f"Department '{department_name}' "
                        f"not found."
                    )


            # -----------------------------
            # CTI CLASS
            # -----------------------------

            if cti_name:

                academic_class = AcademicClass.objects.filter(
                    name__iexact=cti_name
                ).first()

                if academic_class:

                    teacher.cti_class = academic_class

                else:

                    errors.append(
                        f"Row {excel_row}: "
                        f"CTI class '{cti_name}' "
                        f"not found."
                    )


            # -----------------------------
            # SAVE TEACHER
            # -----------------------------

            teacher.save()


            # -----------------------------
            # SUBJECTS
            # -----------------------------

            if subjects_value:

                subject_names = [
                    subject.strip()
                    for subject in subjects_value.split(",")
                    if subject.strip()
                ]

                selected_subjects = []

                for subject_name in subject_names:

                    subject = Subject.objects.filter(
                        name__iexact=subject_name
                    ).first()

                    if subject:

                        selected_subjects.append(subject)

                    else:

                        errors.append(
                            f"Row {excel_row}: "
                            f"Subject '{subject_name}' "
                            f"not found."
                        )


                teacher.subjects.set(
                    selected_subjects
                )

            else:

                teacher.subjects.clear()


            imported += 1


        # -----------------------------
        # RESULT MESSAGE
        # -----------------------------

        if imported:

            messages.success(
                request,
                f"{imported} teacher(s) imported successfully."
            )


        if skipped:

            messages.warning(
                request,
                f"{skipped} row(s) were skipped."
            )


        if errors:

            # Show only first few errors
            error_text = " | ".join(errors[:5])

            messages.warning(
                request,
                error_text
            )


    except Exception as e:

        print(
            "TEACHER UPLOAD ERROR:",
            repr(e)
        )

        messages.error(
            request,
            f"Could not import teachers: {e}"
        )


    return redirect("teachers")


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



@login_required
def delete_all_teachers(request):

    if request.method != "POST":
        return redirect("teachers")

    count = Teacher.objects.count()

    if count == 0:

        messages.warning(
            request,
            "There are no teachers to delete."
        )

        return redirect("teachers")

    Teacher.objects.all().delete()

    messages.success(
        request,
        f"{count} teacher(s) deleted successfully."
    )

    return redirect("teachers")