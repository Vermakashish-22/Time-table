from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.db.models import Q
from django.shortcuts import get_object_or_404, redirect, render

import pandas as pd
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
            Q(floor__icontains=search)
            |
            Q(allotted_to__icontains=search)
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

        floor = request.POST.get(
            "floor",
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

            floor=floor,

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
        floor = request.POST.get("floor", "").strip()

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
        room.floor = floor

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
def upload_rooms(request):

    if request.method != "POST":
        return redirect("rooms")

    uploaded_file = request.FILES.get("file")

    if not uploaded_file:
        messages.error(
            request,
            "Please select an Excel or CSV file."
        )
        return redirect("rooms")

    try:

        # Read Excel / CSV
        df = read_uploaded_excel(uploaded_file)

        # Remove completely empty rows
        df = df.dropna(how="all")

        # Clean column names
        df.columns = [
            str(column).strip().lower()
            for column in df.columns
        ]

        print("================================")
        print("UPLOADED FILE:", uploaded_file.name)
        print("ROOM COLUMNS:", df.columns.tolist())
        print("ROWS:", len(df))
        print("================================")

        # -----------------------------------------
        # FIND COLUMNS
        # -----------------------------------------

        name_column = None
        capacity_column = None
        floor_column = None
        available_column = None
        allotted_column = None

        for column in df.columns:

            cleaned = (
                column
                .replace("_", " ")
                .strip()
            )

            if cleaned in [
                "name",
                "room name",
                "room"
            ]:
                name_column = column

            elif cleaned in [
                "capacity",
                "room capacity"
            ]:
                capacity_column = column

            elif cleaned in [
                "floor",
                "room floor"
            ]:
                floor_column = column

            elif cleaned in [
                "available",
                "availability",
                "is available"
            ]:
                available_column = column

            elif cleaned in [
                "allotted to",
                "allotted",
                "class allotted",
                "class allotted to"
            ]:
                allotted_column = column

        # -----------------------------------------
        # REQUIRED COLUMN
        # -----------------------------------------

        if not name_column:

            messages.error(
                request,
                "Could not find Room Name column."
            )

            return redirect("rooms")

        # -----------------------------------------
        # IMPORT
        # -----------------------------------------

        added = 0
        skipped = 0

        for _, row in df.iterrows():

            # Room name
            name = str(
                row[name_column]
            ).strip()

            # Ignore empty names
            if (
                not name
                or name.lower() == "nan"
            ):
                skipped += 1
                continue

            # Duplicate room name
            if Room.objects.filter(
                name__iexact=name
            ).exists():

                skipped += 1
                continue

            # -------------------------------------
            # CAPACITY
            # -------------------------------------

            capacity = 0

            if capacity_column:

                value = row[capacity_column]

                if value == value:

                    try:
                        capacity = int(float(value))

                    except (ValueError, TypeError):
                        capacity = 0

            # -------------------------------------
            # FLOOR
            # -------------------------------------

            floor = ""

            if floor_column:

                value = row[floor_column]

                if value == value:
                    floor = str(value).strip()

            # -------------------------------------
            # AVAILABILITY
            # -------------------------------------

            available = True

            if available_column:

                value = str(
                    row[available_column]
                ).strip().lower()

                if value in [
                    "no",
                    "false",
                    "0",
                    "unavailable"
                ]:
                    available = False

            # -------------------------------------
            # ALLOTTED TO
            # -------------------------------------

            # Keep this empty for now.
            # Timetable generation will fill it later.

            allotted_to = ""

            if allotted_column:

                value = row[allotted_column]

                if value == value:
                    allotted_to = str(value).strip()

            # -------------------------------------
            # CREATE ROOM
            # -------------------------------------

            Room.objects.create(
                name=name,
                capacity=capacity,
                floor=floor,
                is_available=available,
                allotted_to=allotted_to
            )

            added += 1

        # -----------------------------------------
        # MESSAGES
        # -----------------------------------------

        if added > 0:

            messages.success(
                request,
                f"{added} room(s) imported successfully."
            )

        else:

            messages.warning(
                request,
                "No new rooms were imported."
            )

        if skipped > 0:

            messages.info(
                request,
                f"{skipped} row(s) were skipped."
            )

    except Exception as e:

        print(
            "ROOM UPLOAD ERROR:",
            repr(e)
        )

        messages.error(
            request,
            f"Could not import rooms: {e}"
        )

    return redirect("rooms")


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
def delete_all_rooms(request):

    if request.method == "POST":

        count = Room.objects.count()

        if count > 0:
            Room.objects.all().delete()

            messages.success(
                request,
                f"{count} room(s) deleted successfully."
            )
        else:
            messages.warning(
                request,
                "There are no rooms to delete."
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
            Q(lab_no__icontains=search)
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
def upload_labs(request):

    if request.method != "POST":
        return redirect("labs")

    uploaded_file = request.FILES.get("file")

    if not uploaded_file:
        messages.error(
            request,
            "Please select an Excel or CSV file."
        )
        return redirect("labs")

    try:

        # --------------------------------
        # READ FILE
        # --------------------------------

        file_name = uploaded_file.name.lower()

        if file_name.endswith(".csv"):

            try:

                df = pd.read_csv(
                    uploaded_file,
                    encoding="utf-8"
                )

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
                "Only CSV, XLS or XLSX files are allowed."
            )

            return redirect("labs")


        # --------------------------------
        # CLEAN DATA
        # --------------------------------

        df = df.dropna(how="all")

        df.columns = [
            str(column).strip().upper()
            for column in df.columns
        ]

        print("================================")
        print("UPLOADED LAB FILE:", uploaded_file.name)
        print("COLUMNS:", df.columns.tolist())
        print("ROWS:", len(df))
        print("================================")


        # --------------------------------
        # REQUIRED COLUMNS
        # --------------------------------

        required_columns = [
            "LAB NAME",
            "LAB NO.",
            "CAPACITY",
            "FLOOR",
            "AVAILABLE"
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

            return redirect("labs")


        # --------------------------------
        # IMPORT
        # --------------------------------

        added = 0
        skipped = 0


        for _, row in df.iterrows():

            # ----------------------------
            # LAB NAME
            # ----------------------------

            name = str(
                row["LAB NAME"]
            ).strip()


            # ----------------------------
            # LAB NO.
            # ----------------------------

            lab_no = str(
                row["LAB NO."]
            ).strip()


            # Ignore empty rows

            if (
                not name
                or name.lower() == "nan"
                or not lab_no
                or lab_no.lower() == "nan"
            ):

                skipped += 1
                continue


            # ----------------------------
            # CAPACITY
            # ----------------------------

            capacity = 0

            value = row["CAPACITY"]

            if pd.notna(value):

                try:

                    capacity = int(
                        float(value)
                    )

                except (
                    ValueError,
                    TypeError
                ):

                    capacity = 0


            # ----------------------------
            # FLOOR
            # ----------------------------

            floor = 0

            value = row["FLOOR"]

            if pd.notna(value):

                try:

                    floor = int(
                        float(value)
                    )

                except (
                    ValueError,
                    TypeError
                ):

                    floor = 0


            # ----------------------------
            # AVAILABLE
            # ----------------------------

            available = True

            value = row["AVAILABLE"]

            if pd.notna(value):

                value = str(
                    value
                ).strip().lower()

                if value in [
                    "no",
                    "false",
                    "0",
                    "unavailable"
                ]:

                    available = False

                else:

                    available = True


            # ----------------------------
            # DUPLICATE CHECK
            # ----------------------------

            if Lab.objects.filter(
                lab_no__iexact=lab_no
            ).exists():

                print("================================")
                print("SKIPPED ROW - DUPLICATE LAB NO.")
                print("NAME:", name)
                print("LAB NO.:", lab_no)
                print("================================")

                skipped += 1
                continue


            # ----------------------------
            # CREATE LAB
            # ----------------------------

            Lab.objects.create(

                name=name,

                lab_no=lab_no,

                capacity=capacity,

                floor=floor,

                available=available

            )

            added += 1


        # --------------------------------
        # MESSAGES
        # --------------------------------

        if added > 0:

            messages.success(
                request,
                f"{added} lab(s) imported successfully."
            )

        else:

            messages.warning(
                request,
                "No new labs were imported."
            )


        if skipped > 0:

            messages.info(
                request,
                f"{skipped} row(s) were skipped."
            )


    except Exception as e:

        print(
            "LAB UPLOAD ERROR:",
            repr(e)
        )

        messages.error(
            request,
            f"Could not import labs: {e}"
        )


    return redirect("labs")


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
def delete_all_labs(request):

    if request.method != "POST":
        return redirect("labs")

    count = Lab.objects.count()

    if count == 0:
        messages.warning(
            request,
            "There are no labs to delete."
        )
    else:
        Lab.objects.all().delete()

        messages.success(
            request,
            f"{count} lab(s) deleted successfully."
        )

    return redirect("labs")


@login_required
def subjects(request):

    search = request.GET.get("search", "").strip()

    subjects = Subject.objects.select_related(
        "teacher",
        "teacher__department"
    )

    if search:
        subjects = subjects.filter(
            Q(name__icontains=search) |
            Q(code__icontains=search) |
            Q(teacher__name__icontains=search)
        )

    subjects = subjects.order_by("name")

    return render(
        request,
        "resources/subjects.html",
        {
            "subjects": subjects,
            "search": search,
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


@login_required
def delete_all_subjects(request):

    if request.method != "POST":
        return redirect("subjects")

    count = Subject.objects.count()

    if count == 0:
        messages.info(
            request,
            "There are no subjects to delete."
        )
        return redirect("subjects")

    Subject.objects.all().delete()

    messages.success(
        request,
        f"{count} subject(s) deleted successfully."
    )

    return redirect("subjects")


def read_uploaded_excel(uploaded_file):

    filename = uploaded_file.name.lower()

    try:

        print("================================")
        print("FILE NAME:", uploaded_file.name)
        print("FILE TYPE:", uploaded_file.content_type)
        print("FILE SIZE:", uploaded_file.size)
        print("================================")

        # Excel .xlsx
        if filename.endswith(".xlsx"):

            return pd.read_excel(
                uploaded_file,
                engine="openpyxl"
            )

        # Excel .xls
        elif filename.endswith(".xls"):

            return pd.read_excel(
                uploaded_file,
                engine="xlrd"
            )

        # CSV
        elif filename.endswith(".csv"):

            uploaded_file.seek(0)

            try:
                df = pd.read_csv(
                    uploaded_file,
                    encoding="cp1252"
                )

                print("CSV ENCODING USED: cp1252")

                return df

            except Exception as e:

                print("CP1252 READ ERROR:", repr(e))

                uploaded_file.seek(0)

                # Read bytes and replace any invalid characters
                content = uploaded_file.read()

                text = content.decode(
                    "cp1252",
                    errors="replace"
                )

                from io import StringIO

                df = pd.read_csv(
                    StringIO(text)
                )

                print("CSV READ USING CP1252 WITH REPLACEMENT")

                return df
            
        else:

            raise ValueError(
                "Unsupported file type. "
                "Please upload .xlsx, .xls or .csv"
            )

    except Exception as e:

        print("FILE READING ERROR:", repr(e))

        raise ValueError(
            f"Could not read the file: {e}"
        )

@login_required
def upload_subjects(request):

    if request.method != "POST":
        return redirect("subjects")

    uploaded_file = request.FILES.get("file")

    if not uploaded_file:
        messages.error(
            request,
            "Please select an Excel or CSV file."
        )
        return redirect("subjects")

    try:
        # Read Excel / CSV
        df = read_uploaded_excel(uploaded_file)

        # Remove completely empty rows
        df = df.dropna(how="all")

        # Clean column names
        df.columns = [
            str(column).strip().lower()
            for column in df.columns
        ]

        print("================================")
        print("UPLOADED FILE:", uploaded_file.name)
        print("EXCEL COLUMNS:", df.columns.tolist())
        print("ROWS:", len(df))
        print("================================")

        # -----------------------------------------
        # ACCEPT COMMON COLUMN NAMES
        # -----------------------------------------

        name_column = None
        code_column = None

        for column in df.columns:

            cleaned = column.replace("_", " ").strip()

            if cleaned in [
                "name",
                "subject name",
                "subject"
            ]:
                name_column = column

            if cleaned in [
                "code",
                "subject code",
                "subject_code",
                "course code",
                "course_code"
            ]:
                code_column = column

        # -----------------------------------------
        # CHECK REQUIRED COLUMNS
        # -----------------------------------------

        if not name_column:

            messages.error(
                request,
                "Could not find Subject Name column."
            )

            return redirect("subjects")

        if not code_column:

            messages.error(
                request,
                "Could not find Subject Code column."
            )

            return redirect("subjects")

        # -----------------------------------------
        # IMPORT
        # -----------------------------------------

        added = 0
        skipped = 0

        for _, row in df.iterrows():

            name = str(
                row[name_column]
            ).strip()

            code = str(
                row[code_column]
            ).strip().upper()

            # Ignore empty / NaN values
            # Ignore empty / NaN values
            if (
                not name
                or not code
                or name.lower() == "nan"
                or code.lower() == "nan"
            ):
                skipped += 1
                print("================================")
                print("SKIPPED ROW - EMPTY VALUE")
                print("ROW:", row.to_dict())
                print("NAME:", name)
                print("CODE:", code)
                print("================================")
                continue


            # Check duplicate code
            if Subject.objects.filter(
                name__iexact=name,
                code__iexact=code
            ).exists():

                skipped += 1
                print("================================")
                print("SKIPPED ROW - DUPLICATE CODE")
                print("ROW:", row.to_dict())
                print("NAME:", name)
                print("CODE:", code)
                print("================================")
                continue

            # Create subject
            Subject.objects.create(
                name=name,
                code=code
            )

            added += 1

        # -----------------------------------------
        # MESSAGES
        # -----------------------------------------

        if added > 0:

            messages.success(
                request,
                f"{added} subject(s) imported successfully."
            )

        else:

            messages.warning(
                request,
                "No new subjects were imported."
            )

        if skipped > 0:

            messages.info(
                request,
                f"{skipped} row(s) were skipped."
            )

    except Exception as e:

        print("SUBJECT UPLOAD ERROR:", repr(e))

        messages.error(
            request,
            f"Could not import subjects: {e}"
        )

    return redirect("subjects")