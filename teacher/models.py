from django.db import models


class Subject(models.Model):

    name = models.CharField(max_length=150)

    code = models.CharField(
        max_length=50,
        unique=True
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


class AcademicClass(models.Model):

    name = models.CharField(
        max_length=100,
        unique=True
    )

    student_count = models.PositiveIntegerField(
        default=0
    )

    def __str__(self):
        return self.name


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