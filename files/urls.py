from django.urls import path

from . import views

app_name = "files"

urlpatterns = [
    path("", views.FileListView.as_view(), name="list"),
    path("search/", views.FileSearchView.as_view(), name="search"),
    path("<int:file_id>/", views.FileDetailView.as_view(), name="detail"),
    path("<int:file_id>/status/", views.file_change_status, name="status"),
]
