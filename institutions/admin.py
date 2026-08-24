from django.contrib import admin
from .models import College, Department


@admin.register(College)
class CollegeAdmin(admin.ModelAdmin):

    list_display = (
        'name',
        'academic_session',
    )


@admin.register(Department)
class DepartmentAdmin(admin.ModelAdmin):

    list_display = (
        'name',
        'college',
    )

    list_filter = (
        'college',
    )