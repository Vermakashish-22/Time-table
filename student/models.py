from django.db import models

# Create your models here.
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