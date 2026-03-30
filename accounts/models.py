from django.conf import settings
from django.db import models
from django.contrib.auth.models import User
from django.db.models.signals import post_save
from django.dispatch import receiver


class StudentProfile(models.Model):
    user = models.OneToOneField(settings.AUTH_USER_MODEL, on_delete=models.CASCADE)
    school = models.CharField("学校", max_length=128, blank=True)
    grade = models.CharField("年级", max_length=64, blank=True)
    major_subject = models.CharField("主要科目", max_length=128, blank=True)

    class Meta:
        verbose_name = "学生档案"
        verbose_name_plural = "学生档案"

    def __str__(self) -> str:
        return f"{self.user.username} 的档案"


@receiver(post_save, sender=User)
def create_or_update_student_profile(sender, instance, created, **kwargs):
    if created:
        StudentProfile.objects.create(user=instance)
    else:
        StudentProfile.objects.get_or_create(user=instance)

