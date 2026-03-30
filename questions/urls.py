from django.urls import path

from . import views

app_name = "questions"

urlpatterns = [
    path("", views.question_list, name="list"),
    path("due/", views.due_review_list, name="due"),
    path("upload/", views.question_upload, name="upload"),
    path("<int:pk>/", views.question_detail, name="detail"),
    path("<int:pk>/delete/", views.question_delete, name="delete"),
]

