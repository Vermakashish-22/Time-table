from timetable.models import TimetableEntry


def validate_teacher_conflict(
    teacher,
    time_slot,
    exclude_entry=None
):
    """
    A teacher cannot teach two different classes
    in the same time slot.
    """

    if not teacher or not time_slot:
        return True, None

    queryset = TimetableEntry.objects.filter(
        teacher=teacher,
        time_slot=time_slot,
        is_lunch=False
    )

    if exclude_entry:
        queryset = queryset.exclude(pk=exclude_entry.pk)

    if queryset.exists():
        return False, (
            f"{teacher.name} is already assigned to another class "
            f"at this time."
        )

    return True, None


def validate_room_conflict(
    room,
    time_slot,
    exclude_entry=None
):
    """
    A theory room cannot be assigned to two classes
    at the same time.
    """

    if not room or not time_slot:
        return True, None

    queryset = TimetableEntry.objects.filter(
        room=room,
        time_slot=time_slot,
        is_lunch=False
    )

    if exclude_entry:
        queryset = queryset.exclude(pk=exclude_entry.pk)

    if queryset.exists():
        return False, (
            f"Room {room.name} is already occupied "
            f"at this time."
        )

    return True, None


def validate_lab_conflict(
    lab,
    time_slot,
    exclude_entry=None
):
    """
    A lab cannot be assigned to two classes
    at the same time.
    """

    if not lab or not time_slot:
        return True, None

    queryset = TimetableEntry.objects.filter(
        lab=lab,
        time_slot=time_slot,
        is_lunch=False
    )

    if exclude_entry:
        queryset = queryset.exclude(pk=exclude_entry.pk)

    if queryset.exists():
        return False, (
            f"Lab {lab.name} is already occupied "
            f"at this time."
        )

    return True, None


def validate_subject_weekly_load(
    subject,
    timetable,
    exclude_entry=None
):
    """
    A subject cannot be scheduled more times than
    its configured weekly lecture load.
    """

    if not subject or not timetable:
        return True, None

    required_load = subject.lecture_load

    # 0 means no weekly limit has been configured yet.
    if required_load <= 0:
        return True, None

    queryset = TimetableEntry.objects.filter(
        timetable=timetable,
        subject=subject,
        is_lunch=False
    )

    if exclude_entry:
        queryset = queryset.exclude(pk=exclude_entry.pk)

    current_count = queryset.count()

    if current_count >= required_load:
        return False, (
            f"{subject.name} ({subject.code}) has already "
            f"reached its weekly lecture limit of "
            f"{required_load}."
        )

    return True, None


def validate_subject_daily_limit(
    subject,
    time_slot,
    timetable,
    exclude_entry=None
):
    """
    Prevent a subject from being scheduled more times
    in one day than its configured daily limit.
    """

    if not subject or not time_slot or not timetable:
        return True, None

    if time_slot.is_lunch:
        return True, None

    max_per_day = subject.max_lectures_per_day

    if max_per_day <= 0:
        return True, None

    queryset = TimetableEntry.objects.filter(
        timetable=timetable,
        subject=subject,
        time_slot__day=time_slot.day,
        is_lunch=False
    )

    if exclude_entry:
        queryset = queryset.exclude(pk=exclude_entry.pk)

    current_count = queryset.count()

    if current_count >= max_per_day:
        return False, (
            f"{subject.name} ({subject.code}) cannot be "
            f"scheduled more than {max_per_day} time(s) "
            f"on {time_slot.day}."
        )

    return True, None


def validate_teacher_weekly_load(
    teacher,
    exclude_entry=None
):
    """
    A teacher cannot exceed their configured
    maximum weekly teaching load.

    This is checked across ALL timetables because
    the same teacher may teach multiple classes.
    """

    if not teacher:
        return True, None

    total_load = teacher.total_load

    # 0 means no teacher load has been configured yet.
    if total_load <= 0:
        return True, None

    queryset = TimetableEntry.objects.filter(
        teacher=teacher,
        is_lunch=False
    )

    if exclude_entry:
        queryset = queryset.exclude(pk=exclude_entry.pk)

    current_count = queryset.count()

    if current_count >= total_load:
        return False, (
            f"{teacher.name} has already reached the "
            f"weekly teaching load of {total_load}."
        )

    return True, None


def validate_teacher_daily_free_periods(
    teacher,
    time_slot,
    exclude_entry=None
):
    """
    Ensure that a teacher does not become occupied
    for every available teaching period on a day.

    Current rule:
    Teacher must have at least 1 free teaching period
    on a day that contains more than one teaching period.
    """

    if not teacher or not time_slot:
        return True, None

    if time_slot.is_lunch:
        return True, None

    # Get all teaching slots for this day.
    total_periods = (
        time_slot.__class__.objects
        .filter(
            day=time_slot.day,
            is_lunch=False
        )
        .count()
    )

    if total_periods <= 1:
        return True, None

    queryset = TimetableEntry.objects.filter(
        teacher=teacher,
        time_slot__day=time_slot.day,
        is_lunch=False
    )

    if exclude_entry:
        queryset = queryset.exclude(pk=exclude_entry.pk)

    teacher_periods = queryset.count()

    # Allow the assignment only if at least one period
    # remains free after the new assignment.
    if teacher_periods >= total_periods - 1:
        return False, (
            f"{teacher.name} must have at least one "
            f"free lecture period on {time_slot.day}."
        )

    return True, None


def validate_timetable_entry(
    timetable,
    time_slot,
    subject=None,
    teacher=None,
    room=None,
    lab=None,
    exclude_entry=None
):
    """
    Run all basic constraints before creating/updating
    a timetable entry.
    """

    if not timetable:
        return False, "Timetable is required."

    if not time_slot:
        return False, "Time slot is required."

    if time_slot.is_lunch:
        return False, "A lecture cannot be placed during the break."

    checks = [
        validate_teacher_conflict(
            teacher,
            time_slot,
            exclude_entry
        ),

        validate_room_conflict(
            room,
            time_slot,
            exclude_entry
        ),

        validate_lab_conflict(
            lab,
            time_slot,
            exclude_entry
        ),

        validate_subject_weekly_load(
            subject,
            timetable,
            exclude_entry
        ),

        validate_subject_daily_limit(
            subject,
            time_slot,
            timetable,
            exclude_entry
        ),

        validate_teacher_weekly_load(
            teacher,
            exclude_entry
        ),

        validate_teacher_daily_free_periods(
            teacher,
            time_slot,
            exclude_entry
        ),
    ]

    for is_valid, error_message in checks:
        if not is_valid:
            return False, error_message

    return True, None