from django import forms
from django.contrib.auth.forms import UserCreationForm
from django.contrib.auth.models import User

from .models import StudentProfile


class RegisterForm(UserCreationForm):
    email = forms.EmailField(required=True, label="邮箱")

    class Meta:
        model = User
        fields = ("username", "email", "password1", "password2")


class StudentProfileForm(forms.ModelForm):
    class Meta:
        model = StudentProfile
        fields = ("school", "grade", "major_subject")
        labels = {
            "school": "学校",
            "grade": "年级",
            "major_subject": "主要科目",
        }

