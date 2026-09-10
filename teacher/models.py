from django.db import models
from student.models import AcademicClass

class Subject(models.Model):

    name = models.CharField(
        max_length=150
    )

    code = models.CharField(
        max_length=100,
        unique=True
    )

    department = models.CharField(
        max_length=100,
        blank=True,
        null=True
    )

    lecture_load = models.PositiveIntegerField(
        default=0
    )

    is_lab = models.BooleanField(
        default=False
    )

    together_group = models.CharField(
        max_length=100,
        blank=True,
        null=True,
        help_text="Subjects with the same group can be scheduled together/consecutively"
    )

    requires_consecutive_slots = models.BooleanField(
        default=False,
        help_text="Whether this subject requires consecutive lecture slots"
    )

    max_lectures_per_day = models.PositiveIntegerField(
        default=1,
        help_text="Maximum times this subject can be scheduled in one day"
    )

    academic_classes = models.ManyToManyField(
        AcademicClass,
        blank=True,
        related_name="subjects"
    )

    def __str__(self):
        return f"{self.name} ({self.code})"


class Teacher(models.Model):

    name = models.CharField(
        max_length=150
    )

    email = models.EmailField(
        unique=True,
        blank=True,
        null=True
    )

    designation = models.CharField(
        max_length=150
    )

    total_load = models.PositiveIntegerField(
        default=0,
        help_text="Maximum number of lectures per week"
    )

    subjects = models.ManyToManyField(
        Subject,
        blank=True,
        related_name="teachers"
    )

    department = models.ForeignKey(
        "institutions.Department",
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="teachers"
    )

    cti_class = models.ForeignKey(
        AcademicClass,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="class_teacher"
    )

    created_at = models.DateTimeField(
        auto_now_add=True
    )

    updated_at = models.DateTimeField(
        auto_now=True
    )

    def __str__(self):
        return self.name


class SubjectOffering(models.Model):
    subject = models.ForeignKey(
        Subject,
        on_delete=models.CASCADE,
        related_name="offerings"
    )

    academic_class = models.ForeignKey(
        AcademicClass,
        on_delete=models.CASCADE,
        related_name="subject_offerings"
    )

    group = models.CharField(
        max_length=50,
        blank=True,
        default="",
        help_text="Student group/section for this subject offering, e.g. G1 or G2"
    )

    teachers = models.ManyToManyField(
        Teacher,
        blank=True,
        related_name="subject_offerings"
    )

    weekly_lectures = models.PositiveIntegerField(default=0)

    slot_length = models.PositiveIntegerField(
        default=1,
        help_text="Number of consecutive timetable slots required."
    )

    is_common = models.BooleanField(default=False)

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        constraints = [
            models.UniqueConstraint(
                fields=["subject", "academic_class", "group"],
                name="unique_subject_class_group"
            )
        ]

    def __str__(self):
        group_text = f" - {self.group}" if self.group else ""
        return f"{self.subject.code} - {self.academic_class.name}{group_text}"