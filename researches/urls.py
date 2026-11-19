from django.urls import path

from files.views import file_upload

from . import views

app_name = "researches"

urlpatterns = [
    path("", views.research_list, name="list"),
    path("new/", views.research_create, name="create"),
    path("statistics/", views.statistics, name="statistics"),
    path("<slug:slug>/", views.research_detail, name="detail"),
    path("<slug:slug>/edit/", views.research_update, name="update"),
    path("<slug:slug>/upload/", file_upload, name="upload"),
]
