import re
import pandas as pd

from django.core.management.base import BaseCommand
from django.db import transaction

from teacher.models import Subject, Teacher, SubjectOffering
from student.models import AcademicClass

CLASSWISE_FILE = "TIME TABLE EXCEL FILES/CLASS WISE SUBJECT DETAIL_4-AUG-2026.xlsx"
SUBJECT_TIME_FILE = "TIME TABLE EXCEL FILES/Subjects_With_Subject_Time (1).xlsx"

def clean_text(value):
    if pd.isna(value):
        return ""

    value = str(value).strip()

    # Normalize unusual spaces
    value = value.replace("\xa0", " ")
    value = re.sub(r"\s+", " ", value)

    return value.strip()


def normalize_name(value):
    """
    Normalize faculty names so that small differences
    in spaces/capitalization do not create duplicate teachers.
    """
    value = clean_text(value)

    if not value:
        return ""

    return value.lower()

def extract_teacher_group(name):
    """
    Extract a group such as G1 or G2 from the end of a teacher name.

    Examples:
        "Ms. Meghdeep Kaur (G1)"
            -> ("Ms. Meghdeep Kaur", "G1")

        "Mr. Naveen Chadha (g2)"
            -> ("Mr. Naveen Chadha", "G2")

        "Dr. Nipun Chhabra"
            -> ("Dr. Nipun Chhabra", "")
    """
    name = clean_text(name)

    match = re.search(
        r"\s*\(\s*(G\d+)\s*\)\s*$",
        name,
        flags=re.IGNORECASE
    )

    if not match:
        return name, ""

    base_name = clean_text(name[:match.start()])
    group = match.group(1).upper()

    return base_name, group


def normalize_code(value):
    """
    Normalize course codes without changing their meaning.
    """
    value = clean_text(value)

    if not value:
        return ""

    value = value.replace("–", "-")
    value = value.replace("—", "-")

    return value.strip()


def get_semester(programme):
    """
    Extract semester/year number from values such as:

    BTech 1
    BTech 5 CSE
    BTech 7 AIML
    BCA 3
    MCA 1
    """

    programme = clean_text(programme)

    match = re.search(r"\b([1-8])\b", programme)

    if match:
        return int(match.group(1))

    return None


def get_programme_name(programme):
    """
    Extract the programme name.

    Examples:

    BTech 5 CSE
        -> BTech CSE

    BTech 7 AIML
        -> BTech AIML

    BCA 1
        -> BCA

    MCA 3
        -> MCA
    """

    programme = clean_text(programme)

    if not programme:
        return ""

    programme = re.sub(
        r"\b([1-8])\b",
        "",
        programme,
        count=1
    )

    programme = re.sub(
        r"\s+",
        " ",
        programme
    ).strip()

    return programme


def get_section(programme):
    """
    Extract explicit section information.

    Examples:

    BTech 5 CSE (E1)
        -> E1

    BTech 7 CSE
        -> ""

    """

    programme = clean_text(programme)

    match = re.search(
        r"\(([A-Za-z0-9]+)\)",
        programme
    )

    if match:
        return match.group(1)

    return ""


def is_lab_subject(name, subject_time=""):
    """
    Detect practical/lab subjects from the subject name
    or Subject Time column.
    """

    name = clean_text(name).lower()
    subject_time = clean_text(subject_time).lower()

    if "lab" in name:
        return True

    if "laboratory" in name:
        return True

    if "practical" in subject_time:
        return True

    if subject_time == "lab":
        return True

    return False


class Command(BaseCommand):

    help = (
        "Import subjects, classes, faculty and "
        "class-subject allocations from Excel."
    )

    @transaction.atomic
    def handle(self, *args, **options):

        self.stdout.write(
            self.style.WARNING(
                "Starting Excel import..."
            )
        )

        # =====================================================
        # LOAD SUBJECT-TIME FILE
        # =====================================================

        subject_time_map = {}

        try:
            time_df = pd.read_excel(
                SUBJECT_TIME_FILE,
                sheet_name="Subjects"
            )

            time_df.columns = time_df.columns.str.strip()

            subject_time_map = {}

            for _, row in time_df.iterrows():
                course_code = str(row.get("Course Code", "")).strip()

                if not course_code or course_code == "nan":
                    continue

                subject_time = str(row.get("Subject Time", "")).strip().lower()

                try:
                    length = int(row.get("Length", 1))
                except (ValueError, TypeError):
                    length = 1

                if length < 1:
                    length = 1

                subject_time_map[course_code] = {
                    "subject_time": subject_time,
                    "length": length,
                }

            for _, row in time_df.iterrows():

                code = normalize_code(
                    row.get("Course Code", "")
                )

                if not code:
                    continue

                subject_time_map[code] = {
                    "subject_time": clean_text(
                        row.get("Subject Time", "")
                    ),
                    "length": (
                        int(row.get("Length", 1))
                        if not pd.isna(row.get("Length", 1))
                        else 1
                    ),
                    "department": clean_text(
                        row.get("Department", "")
                    )
                }

        except Exception as e:

            self.stdout.write(
                self.style.ERROR(
                    f"Could not read subject-time file: {e}"
                )
            )

            return

        # =====================================================
        # LOAD CLASS-WISE FILE
        # =====================================================

        excel = pd.ExcelFile(CLASSWISE_FILE)

        total_subjects = 0
        total_classes = 0
        total_offerings = 0
        total_teachers = 0

        # =====================================================
        # PROCESS BCA / MCA
        # =====================================================

        if "BCA MCA" in excel.sheet_names:

            df = pd.read_excel(
                CLASSWISE_FILE,
                sheet_name="BCA MCA",
                header=1
            )

            for _, row in df.iterrows():

                programme = clean_text(
                    row.get("Programme", "")
                )

                code = normalize_code(
                    row.get("Course Code", "")
                )

                name = clean_text(
                    row.get("Name", "")
                )

                faculty = clean_text(
                    row.get("Name of Faculty", "")
                )

                allocated = row.get(
                    "Lectures Allocated",
                    0
                )

                if not programme or not code or not name:
                    continue

                try:
                    weekly_lectures = int(
                        float(allocated)
                    )
                except (ValueError, TypeError):
                    weekly_lectures = 0

                total_classes += self.import_row(
                    programme=programme,
                    code=code,
                    name=name,
                    faculty=faculty,
                    weekly_lectures=weekly_lectures,
                    subject_time_map=subject_time_map,
                    counters={
                        "subjects": 0,
                        "offerings": 0,
                        "teachers": 0,
                    }
                )

        # =====================================================
        # PROCESS BTECH
        # =====================================================

        if "B Tech" in excel.sheet_names:

            df = pd.read_excel(
                CLASSWISE_FILE,
                sheet_name="B Tech",
                header=2
            )

            for _, row in df.iterrows():

                programme = clean_text(
                    row.get("Programme", "")
                )

                code = normalize_code(
                    row.get("Course Code", "")
                )

                name = clean_text(
                    row.get("Name", "")
                )

                faculty = clean_text(
                    row.get("Name of Faculty", "")
                )

                allocated = row.get(
                    "Lectures Allocated",
                    0
                )

                common = clean_text(
                    row.get("Common", "")
                )

                if not programme or not code or not name:
                    continue

                try:
                    weekly_lectures = int(
                        float(allocated)
                    )
                except (ValueError, TypeError):
                    weekly_lectures = 0

                counters = {
                    "subjects": 0,
                    "offerings": 0,
                    "teachers": 0,
                }

                self.import_row(
                    programme=programme,
                    code=code,
                    name=name,
                    faculty=faculty,
                    weekly_lectures=weekly_lectures,
                    subject_time_map=subject_time_map,
                    counters=counters,
                    common=common
                )

        # =====================================================
        # IMPORT FACULTY TOTAL LOADS
        # =====================================================

        if "4-8-2026" in excel.sheet_names:

            df = pd.read_excel(
                CLASSWISE_FILE,
                sheet_name="4-8-2026",
                header=3
            )

            current_teacher = None
            current_total = None

            for _, row in df.iterrows():

                faculty = clean_text(
                    row.get("Faculty", "")
                )

                total = row.get("Total", "")

                # A faculty row starts a new faculty block.
                if faculty:

                    # Ignore headings such as "Total"
                    if faculty.lower() in [
                        "faculty",
                        "total",
                        "management faculty",
                        "it engg faculty other dept",
                    ]:
                        continue

                    # Ignore category rows.
                    if faculty.lower() in [
                        "hod, set",
                        "theory",
                        "lab/ workshop/ st",
                        "ctp/ eep/ sep/ pep",
                        "cti, btech 5",
                        "cti btech 1",
                        "cti btech 3",
                        "cti bca 1",
                        "cti, bca 3",
                        "cti, bca 5",
                        "cti, mca 1",
                        "cti, mca 3",
                        "apc, set",
                    ]:
                        continue

                    # Faculty names normally contain alphabetic text
                    # and are followed by a numeric total.
                    if not re.search(
                        r"[A-Za-z]",
                        faculty
                    ):
                        continue

                    current_teacher = faculty

                    try:
                        current_total = int(
                            float(total)
                        )
                    except (
                        ValueError,
                        TypeError
                    ):
                        current_total = None

                    if current_total is not None:

                        teacher = self.get_teacher(
                            current_teacher
                        )

                        teacher.total_load = (
                            current_total
                        )

                        teacher.save(
                            update_fields=[
                                "total_load"
                            ]
                        )

        # =====================================================
        # FINAL COUNTS
        # =====================================================

        total_subjects = Subject.objects.count()
        total_teachers = Teacher.objects.count()
        total_classes = AcademicClass.objects.count()
        total_offerings = SubjectOffering.objects.count()

        self.stdout.write("")
        self.stdout.write(
            self.style.SUCCESS(
                "======================================"
            )
        )

        self.stdout.write(
            self.style.SUCCESS(
                "EXCEL IMPORT COMPLETED"
            )
        )

        self.stdout.write(
            f"Classes: {total_classes}"
        )

        self.stdout.write(
            f"Subjects: {total_subjects}"
        )

        self.stdout.write(
            f"Teachers: {total_teachers}"
        )

        self.stdout.write(
            f"Subject Offerings: {total_offerings}"
        )

        self.stdout.write(
            self.style.SUCCESS(
                "======================================"
            )
        )

    # =========================================================
    # TEACHER
    # =========================================================

    def get_teacher(self, name):
        normalized = normalize_name(name)
        for teacher in Teacher.objects.all():
            if normalize_name(
                teacher.name
            ) == normalized:
                return teacher
        return Teacher.objects.create(
            name=clean_text(name),
            email=None,
            designation="Faculty"
        )

    # =========================================================
    # IMPORT ONE ROW
    # =========================================================

    def import_row(
        self,
        programme,
        code,
        name,
        faculty,
        weekly_lectures,
        subject_time_map,
        counters,
        common=""
    ):

        # -----------------------------------------------------
        # CLASS
        # -----------------------------------------------------

        semester = get_semester(
            programme
        )

        programme_name = get_programme_name(
            programme
        )

        section = get_section(
            programme
        )

        academic_class, created = (
            AcademicClass.objects.get_or_create(
                name=programme,
                defaults={
                    "programme": programme_name,
                    "semester": semester,
                    "section": section,
                }
            )
        )

        if not created:

            changed = False

            if academic_class.programme != programme_name:
                academic_class.programme = (
                    programme_name
                )
                changed = True

            if academic_class.semester != semester:
                academic_class.semester = semester
                changed = True

            if academic_class.section != section:
                academic_class.section = section
                changed = True

            if changed:
                academic_class.save()

        # -----------------------------------------------------
        # SUBJECT TIME INFORMATION
        # -----------------------------------------------------

        time_info = subject_time_map.get(
            code,
            {}
        )

        subject_time = time_info.get(
            "subject_time",
            ""
        )

        slot_length = time_info.get(
            "length",
            1
        )

        department = time_info.get(
            "department",
            ""
        )

        lab = is_lab_subject(
            name,
            subject_time
        )

        # -----------------------------------------------------
        # SUBJECT
        # -----------------------------------------------------

        subject, created = Subject.objects.get_or_create(
            code=code,
            defaults={
                "name": name,
                "department": department or None,
                "lecture_load": weekly_lectures,
                "is_lab": lab,
            }
        )

        if not created:

            subject.name = name

            if department:
                subject.department = department

            subject.is_lab = lab

            # Keep the larger configured load.
            # This avoids accidentally reducing a load
            # when the same common subject appears again.
            if weekly_lectures > subject.lecture_load:
                subject.lecture_load = weekly_lectures

            subject.save()

        # -----------------------------------------------------
        # CONNECT SUBJECT TO CLASS
        # -----------------------------------------------------

        subject.academic_classes.add(
            academic_class
        )

        # -----------------------------------------------------
        # TEACHER + SUBJECT OFFERING
        # -----------------------------------------------------

        faculty_parts = []

        if faculty:
            faculty_parts = re.split(
                r"\s*/\s*|\s*\+\s*",
                faculty
            )

            faculty_parts = [
                clean_text(x)
                for x in faculty_parts
                if clean_text(x)
            ]

        # Create the offering ONCE.
        offering, _ = SubjectOffering.objects.get_or_create(
            subject=subject,
            academic_class=academic_class,
            defaults={
                "weekly_lectures": weekly_lectures,
                "slot_length": slot_length,
                "is_common": bool(common),
            }
        )

        # Update offering information.
        offering.weekly_lectures = weekly_lectures
        offering.slot_length = slot_length

        if common:
            offering.is_common = True

        offering.save()

        # Add teachers to the offering.
        for faculty_name in faculty_parts:
            base_teacher_name, teacher_group = extract_teacher_group(faculty_name)

            teacher = self.get_teacher(base_teacher_name)

            offering, created = SubjectOffering.objects.get_or_create(
                subject=subject,
                academic_class=academic_class,
                group=teacher_group,
                defaults={
                    "weekly_lectures": weekly_lectures,
                    "slot_length": slot_length,
                    "is_common": is_common,
                }
            )

            offering.weekly_lectures = weekly_lectures
            offering.slot_length = slot_length
            offering.is_common = is_common
            offering.save()

            offering.teachers.add(teacher)

            counters["offerings"] += 1
        else:

            # Create offering even when faculty
            # information is unavailable.
            offering, _ = (
                SubjectOffering.objects.get_or_create(
                    subject=subject,
                    academic_class=academic_class,
                    defaults={
                        "weekly_lectures":
                            weekly_lectures,
                        "slot_length":
                            slot_length,
                        "is_common":
                            bool(common),
                    }
                )
            )

            offering.weekly_lectures = (
                weekly_lectures
            )

            offering.slot_length = (
                slot_length
            )

            if common:
                offering.is_common = True

            offering.save()

        counters["subjects"] += 1

        return academic_class.id