from django.db import models
from student.models import AcademicClass
from teacher.models import Subject, Teacher
from resources.models import Room,Lab


class TimeSlot(models.Model):
    day = models.CharField(max_length=20)
    day_order = models.PositiveIntegerField(default=99)
    period_number = models.PositiveIntegerField()
    start_time = models.TimeField()
    end_time = models.TimeField()
    is_lunch = models.BooleanField(default=False)

    class Meta:
        ordering = ["day_order", "period_number"]
        unique_together = ("day", "period_number")

    def __str__(self):
        if self.is_lunch:
            return f"{self.day} - Lunch"
        return f"{self.day} - Period {self.period_number} ({self.start_time} - {self.end_time})"



class Timetable(models.Model):

    name = models.CharField(
        max_length=150
    )

    academic_session = models.CharField(
        max_length=20,
        default="2026-27"
    )

    academic_class = models.ForeignKey(
        AcademicClass,
        on_delete=models.CASCADE,
        related_name="timetables",
        null=True,
        blank=True
    )

    created_at = models.DateTimeField(
        auto_now_add=True
    )

    updated_at = models.DateTimeField(
        auto_now=True
    )

    def __str__(self):
        return self.name



class TimetableEntry(models.Model):

    timetable = models.ForeignKey(
        Timetable,
        on_delete=models.CASCADE,
        related_name="entries"
    )

    time_slot = models.ForeignKey(
        TimeSlot,
        on_delete=models.CASCADE,
        related_name="timetable_entries"
    )

    subject = models.ForeignKey(
        Subject,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="timetable_entries"
    )

    teacher = models.ForeignKey(
        Teacher,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="timetable_entries"
    )

    room = models.ForeignKey(
        Room,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="timetable_entries"
    )

    lab = models.ForeignKey(
        Lab,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="timetable_entries"
    )

    is_lunch = models.BooleanField(
        default=False
    )

    class Meta:
        unique_together = (
            "timetable",
            "time_slot",
        )

    def __str__(self):
        if self.is_lunch:
            return (
                f"{self.timetable.academic_class.name} "
                f"- Lunch"
            )

        return (
            f"{self.timetable.academic_class.name} - "
            f"{self.subject} - "
            f"{self.time_slot}"
        )