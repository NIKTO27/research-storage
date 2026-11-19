from django.urls import path

from . import views

app_name = "files"

urlpatterns = [
    path("", views.file_list, name="list"),
    path("search/", views.file_search, name="search"),
    path("<int:file_id>/", views.file_detail, name="detail"),
    path("<int:file_id>/status/", views.file_change_status, name="status"),
]
