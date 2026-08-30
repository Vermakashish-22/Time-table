from django.db import models
from student.models import AcademicClass

class Subject(models.Model):

    name = models.CharField(
        max_length=150
    )

    code = models.CharField(
        max_length=100,
    )

    department = models.CharField(
        max_length=100,
        blank=True,
        null=True
    )

    lecture_load = models.PositiveIntegerField(
        default=0
    )

    teacher = models.ForeignKey(
        "teacher.Teacher",
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="taught_subjects"
    )

    def __str__(self):
        return f"{self.name} ({self.code})"


class Teacher(models.Model):

    name = models.CharField(
        max_length=150
    )

    email = models.EmailField(
        unique=True
    )

    designation = models.CharField(
        max_length=150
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