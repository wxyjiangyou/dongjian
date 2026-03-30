from django.contrib import admin
from .models import Tag, QuestionImage


@admin.register(Tag)
class TagAdmin(admin.ModelAdmin):
    list_display = ("name", "category", "slug")
    search_fields = ("name", "category")
    prepopulated_fields = {"slug": ("name",)}


@admin.register(QuestionImage)
class QuestionImageAdmin(admin.ModelAdmin):
    list_display = (
        "user", "status", "review_count",
        "created_at", "next_review_at"
    )
    list_filter = ("status", "tags", "created_at")
    search_fields = ("description", "analysis", "user__username")
    filter_horizontal = ("tags",)
    date_hierarchy = "created_at"