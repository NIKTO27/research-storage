from django.urls import path

from . import views

urlpatterns = [
    path("", views.file_list, name="files"),
    path("<int:file_id>/", views.file_detail, name="file_detail"),
]
