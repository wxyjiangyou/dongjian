from django.conf import settings
from django.db import models


class CounselingSession(models.Model):
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="counseling_sessions",
    )
    started_at = models.DateTimeField("开始时间", auto_now_add=True)
    ended_at = models.DateTimeField("结束时间", null=True, blank=True)
    mood_label = models.CharField(
        "情绪标签",
        max_length=64,
        blank=True,
        help_text="系统评估的本轮主要情绪",
    )

    class Meta:
        verbose_name = "疏导会话"
        verbose_name_plural = "疏导会话"
        ordering = ["-started_at"]

    def __str__(self):
        return f"{self.user.username} @ {self.started_at}"


class Message(models.Model):
    SENDER_USER = "user"
    SENDER_ASSISTANT = "assistant"
    SENDER_CHOICES = [
        (SENDER_USER, "用户"),
        (SENDER_ASSISTANT, "助手"),
    ]

    session = models.ForeignKey(
        CounselingSession,
        on_delete=models.CASCADE,
        related_name="messages",
    )
    sender = models.CharField("发送方", max_length=16, choices=SENDER_CHOICES)
    content = models.TextField("内容")
    created_at = models.DateTimeField("发送时间", auto_now_add=True)

    class Meta:
        verbose_name = "消息"
        verbose_name_plural = "消息"
        ordering = ["created_at"]

    def __str__(self):
        return f"{self.get_sender_display()}: {self.content[:30]}..."
