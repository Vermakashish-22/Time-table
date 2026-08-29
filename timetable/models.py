from django.db import models


class Timetable(models.Model):
    name = models.CharField(max_length=150)

    academic_session = models.CharField(
        max_length=20,
        default="2026-27"
    )

    created_at = models.DateTimeField(auto_now_add=True)

    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return self.name