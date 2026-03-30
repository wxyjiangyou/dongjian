from django.conf import settings
from django.db import models


class Tag(models.Model):
    name = models.CharField("名称", max_length=64, unique=True)
    category = models.CharField("类别", max_length=128, blank=True)
    slug = models.SlugField("标识", max_length=64, unique=True)

    class Meta:
        verbose_name = "标签"
        verbose_name_plural = "标签"

    def __str__(self) -> str:
        return self.name


class QuestionImage(models.Model):
    STATUS_NEW = "new"
    STATUS_LEARNING = "learning"
    STATUS_MASTERED = "mastered"
    STATUS_CHOICES = [
        (STATUS_NEW, "未复习"),
        (STATUS_LEARNING, "待巩固"),
        (STATUS_MASTERED, "已掌握"),
    ]

    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="question_images",
    )
    image = models.ImageField("题目照片", upload_to="questions/")
    description = models.TextField("题目描述（可选）", blank=True)
    analysis = models.TextField("错误原因与反思（可选）", blank=True)
    tags = models.ManyToManyField(
        Tag,
        verbose_name="知识点标签",
        blank=True,
        related_name="questions",
    )
    status = models.CharField(
        "复习状态",
        max_length=16,
        choices=STATUS_CHOICES,
        default=STATUS_NEW,
    )
    created_at = models.DateTimeField("创建时间", auto_now_add=True)
    updated_at = models.DateTimeField("更新时间", auto_now=True)
    last_reviewed_at = models.DateTimeField("最后复习时间", null=True, blank=True)
    next_review_at = models.DateTimeField("下次建议复习时间", null=True, blank=True)
    review_count = models.PositiveIntegerField("复习次数", default=0)

    class Meta:
        verbose_name = "错题"
        verbose_name_plural = "错题"
        ordering = ["-created_at"]

    def __str__(self) -> str:
        return f"{self.user.username} 的错题 {self.pk}"

