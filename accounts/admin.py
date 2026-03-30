from django.contrib import admin

from .models import StudentProfile


@admin.register(StudentProfile)
class StudentProfileAdmin(admin.ModelAdmin):
    list_display = ("user", "school", "grade", "major_subject")
    search_fields = ("user__username", "school", "grade", "major_subject")

