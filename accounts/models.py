import uuid
from django.contrib.auth.models import AbstractUser
from django.db import models


class User(AbstractUser):

    ROLE_CHOICES = (
        ('college_admin', 'College Admin'),
        ('department_admin', 'Department Admin'),
    )

    email = models.EmailField(unique=True)

    phone = models.CharField(
        max_length=15,
        blank=True,
        null=True
    )

    email_verified = models.BooleanField(
        default=False
    )

    college = models.ForeignKey(
        'institutions.College',
        on_delete=models.CASCADE,
        null=True,
        blank=True,
        related_name='users'
    )

    department = models.ForeignKey(
        'institutions.Department',
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='users'
    )

    role = models.CharField(
        max_length=30,
        choices=ROLE_CHOICES,
        default='college_admin'
    )

    USERNAME_FIELD = 'email'
    REQUIRED_FIELDS = []

    def __str__(self):
        return self.email


class PendingUser(models.Model):

    full_name = models.CharField(max_length=150)

    email = models.EmailField(unique=True)

    phone = models.CharField(
        max_length=15,
        blank=True,
        null=True
    )

    password_hash = models.CharField(max_length=255)

    college = models.ForeignKey(
        'institutions.College',
        on_delete=models.CASCADE
    )

    role = models.CharField(
        max_length=30,
        default='college_admin'
    )

    verification_token = models.UUIDField(
        default=uuid.uuid4,
        unique=True,
        editable=False
    )

    created_at = models.DateTimeField(
        auto_now_add=True
    )

    def __str__(self):
        return self.email