from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.shortcuts import get_object_or_404, redirect, render
from student.models import AcademicClass
from teacher.models import Teacher
from django.db.models import Q
import pandas as pd

@login_required
def students(request):

    search = request.GET.get(
        "search",
        ""
    ).strip()

    classes = AcademicClass.objects.all().order_by("name")

    if search:

        classes = classes.filter(
            Q(name__icontains=search)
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


import pandas as pd

@login_required
def upload_classes(request):

    if request.method != "POST":
        return redirect("students")

    uploaded_file = request.FILES.get("file")

    if not uploaded_file:
        messages.error(request, "Please select a file.")
        return redirect("students")

    try:

        file_name = uploaded_file.name.lower()

        # -------------------------
        # READ FILE
        # -------------------------

        if file_name.endswith(".csv"):

            try:
                df = pd.read_csv(uploaded_file)
            except UnicodeDecodeError:
                uploaded_file.seek(0)
                df = pd.read_csv(
                    uploaded_file,
                    encoding="cp1252"
                )

        elif file_name.endswith((".xlsx", ".xls")):

            df = pd.read_excel(uploaded_file)

        else:

            messages.error(
                request,
                "Only CSV or Excel files are allowed."
            )

            return redirect("students")


        # -------------------------
        # CLEAN COLUMNS
        # -------------------------

        df.columns = [
            str(col).strip().lower()
            for col in df.columns
        ]

        print("================================")
        print("UPLOADED FILE:", uploaded_file.name)
        print("COLUMNS:", df.columns.tolist())
        print("ROWS:", len(df))
        print("================================")


        # -------------------------
        # CHECK REQUIRED COLUMNS
        # -------------------------

        required_columns = [
            "classes",
            "studentcount",
            "cti"
        ]

        missing = [
            col
            for col in required_columns
            if col not in df.columns
        ]

        if missing:

            messages.error(
                request,
                f"Missing columns: {', '.join(missing)}"
            )

            return redirect("students")


        added = 0
        skipped = 0
        cti_assigned = 0


        # -------------------------
        # IMPORT ROWS
        # -------------------------

        for _, row in df.iterrows():

            class_name = str(
                row["classes"]
            ).strip()

            cti_name = str(
                row["cti"]
            ).strip()


            # Ignore empty rows

            if (
                not class_name
                or class_name.lower() == "nan"
            ):
                skipped += 1
                continue


            # -------------------------
            # STUDENT COUNT
            # -------------------------

            student_count = 0

            if pd.notna(row["studentcount"]):

                try:
                    student_count = int(
                        float(row["studentcount"])
                    )

                except (
                    ValueError,
                    TypeError
                ):
                    student_count = 0


            # -------------------------
            # DUPLICATE CLASS
            # -------------------------

            academic_class = AcademicClass.objects.filter(
                name__iexact=class_name
            ).first()


            if academic_class:

                # Update existing class

                academic_class.student_count = student_count
                academic_class.save()

                print(
                    "UPDATED CLASS:",
                    class_name
                )

            else:

                # Create new class

                academic_class = AcademicClass.objects.create(
                    name=class_name,
                    student_count=student_count
                )

                added += 1

                print(
                    "ADDED CLASS:",
                    class_name,
                    "| STUDENTS:",
                    student_count
                )


            # -------------------------
            # CTI ASSIGNMENT
            # -------------------------

            if (
                cti_name
                and cti_name.lower() != "nan"
            ):

                teacher = Teacher.objects.filter(
                    name__iexact=cti_name
                ).first()

                if teacher:

                    teacher.cti_class = academic_class
                    teacher.save(
                        update_fields=["cti_class"]
                    )

                    cti_assigned += 1

                    print(
                        "CTI ASSIGNED:",
                        cti_name,
                        "->",
                        class_name
                    )

                else:

                    print(
                        "CTI NOT FOUND:",
                        cti_name
                    )


        # -------------------------
        # MESSAGES
        # -------------------------

        messages.success(
            request,
            f"{added} new class(es) imported successfully."
        )

        if cti_assigned:

            messages.info(
                request,
                f"{cti_assigned} CTI assignment(s) completed."
            )

        if skipped:

            messages.warning(
                request,
                f"{skipped} row(s) skipped."
            )


    except Exception as e:

        print("================================")
        print("CLASS UPLOAD ERROR:", repr(e))
        print("================================")

        messages.error(
            request,
            f"Could not import classes: {e}"
        )


    return redirect("students")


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

@login_required
def delete_all_classes(request):

    if request.method == "POST":

        count = AcademicClass.objects.count()

        if count > 0:

            AcademicClass.objects.all().delete()

            messages.success(
                request,
                f"{count} class(es) deleted successfully."
            )

        else:

            messages.warning(
                request,
                "There are no classes to delete."
            )

    return redirect("students")