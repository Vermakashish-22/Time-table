from django.db import models


class College(models.Model):

    name = models.CharField(
        max_length=200
    )

    logo = models.ImageField(
        upload_to="college/",
        blank=True,
        null=True
    )

    academic_session = models.CharField(
        max_length=20,
        default="2026-27"
    )

    def __str__(self):
        return self.name


class Department(models.Model):

    college = models.ForeignKey(
        College,
        on_delete=models.CASCADE,
        related_name="departments"
    )

    name = models.CharField(
        max_length=150
    )

    def __str__(self):
        return self.name