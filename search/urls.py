from django.urls import path

from . import views

urlpatterns = [
    path("", views.index, name="index"),
    path("upload/", views.upload, name="upload"),
    path("delete/<int:document_id>/", views.delete, name="delete"),
    path("status/", views.status_json, name="status"),
]
