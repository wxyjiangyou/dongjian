from django.contrib import admin
from .models import CounselingSession, Message


class MessageInline(admin.TabularInline):
    model = Message
    extra = 0
    readonly_fields = ("sender", "content", "created_at")


@admin.register(CounselingSession)
class CounselingSessionAdmin(admin.ModelAdmin):
    list_display = ("user", "started_at", "mood_label")
    list_filter = ("mood_label",)
    inlines = [MessageInline]


@admin.register(Message)
class MessageAdmin(admin.ModelAdmin):
    list_display = ("session", "sender", "content_preview", "created_at")
    list_filter = ("sender",)

    def content_preview(self, obj):
        return (obj.content or "")[:50] + ("…" if len(obj.content or "") > 50 else "")

    content_preview.short_description = "内容"
