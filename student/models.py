from django.db import models

# Create your models here.
class AcademicClass(models.Model):
    name = models.CharField(max_length=100, unique=True)

    programme = models.CharField(
        max_length=100,
        blank=True,
        null=True
    )

    semester = models.PositiveIntegerField(
        blank=True,
        null=True
    )

    section = models.CharField(
        max_length=50,
        blank=True,
        null=True
    )

    student_count = models.PositiveIntegerField(default=0)

    def __str__(self):
        return self.name