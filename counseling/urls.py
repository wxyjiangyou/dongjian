from django.urls import path

from . import views

app_name = "counseling"

urlpatterns = [
    path("chat/", views.chat_view, name="chat"),
]
