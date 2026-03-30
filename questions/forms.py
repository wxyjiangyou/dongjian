from django import forms

from .models import QuestionImage, Tag


class QuestionImageForm(forms.ModelForm):
    class Meta:
        model = QuestionImage
        fields = ("image", "description", "analysis", "tags", "status")
        labels = {
            "image": "题目照片",
            "description": "题目描述",
            "analysis": "错误原因与反思",
            "tags": "知识点标签",
            "status": "复习状态",
        }
        widgets = {
            "description": forms.Textarea(attrs={"rows": 3}),
            "analysis": forms.Textarea(attrs={"rows": 4}),
        }


class QuestionFilterForm(forms.Form):
    tag = forms.ModelChoiceField(
        label="标签",
        queryset=Tag.objects.all(),
        required=False,
    )
    status = forms.ChoiceField(
        label="复习状态",
        choices=[("", "全部")] + list(QuestionImage.STATUS_CHOICES),
        required=False,
    )
    q = forms.CharField(label="关键词", required=False)

