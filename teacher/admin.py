from django.contrib import admin

from .models import Teacher, Subject, AcademicClass


@admin.register(Teacher)
class TeacherAdmin(admin.ModelAdmin):

    list_display = (
        "name",
        "email",
        "designation",
        "cti_class",
    )

    search_fields = (
        "name",
        "email",
        "designation",
    )

    filter_horizontal = (
        "subjects",
    )


@admin.register(Subject)
class SubjectAdmin(admin.ModelAdmin):

    list_display = (
        "name",
        "code",
    )

    search_fields = (
        "name",
        "code",
    )


@admin.register(AcademicClass)
class AcademicClassAdmin(admin.ModelAdmin):

    list_display = (
        "name",
    )

    search_fields = (
        "name",
    )