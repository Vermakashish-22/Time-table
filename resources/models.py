from django.db import models



class Room(models.Model):

    name = models.CharField(
        max_length=100,
        unique=True
    )

    capacity = models.PositiveIntegerField(
        default=0
    )

    location = models.CharField(
        max_length=150,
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
        max_length=100,
        unique=True
    )

    capacity = models.PositiveIntegerField(
        default=0
    )

    location = models.CharField(
        max_length=150,
        blank=True
    )

    equipment = models.TextField(
        blank=True
    )

    is_available = models.BooleanField(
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