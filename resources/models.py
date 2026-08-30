from django.db import models



class Room(models.Model):

    name = models.CharField(
        max_length=100,
        unique=True
    )

    capacity = models.PositiveIntegerField(
        default=0
    )

    floor = models.CharField(
        max_length=50,
        blank=True
    )

    is_available = models.BooleanField(
        default=True
    )

    allotted_to = models.CharField(
        max_length=150,
        blank=True,
        null=True
    )

    created_at = models.DateTimeField(
        auto_now_add=True
    )

    updated_at = models.DateTimeField(
        auto_now=True
    )

    def __str__(self):
        return self.name



class Lab(models.Model):

    name = models.CharField(
        max_length=100
    )

    lab_no = models.CharField(
        max_length=100,
        default=""
    )

    capacity = models.PositiveIntegerField(
        default=0
    )

    floor = models.IntegerField(
        default=0
    )

    available = models.BooleanField(
        default=True
    )

    created_at = models.DateTimeField(
        auto_now_add=True
    )

    updated_at = models.DateTimeField(
        auto_now=True
    )

    def __str__(self):
        return self.name