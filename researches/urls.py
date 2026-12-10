from django.urls import path

from files.views import FileUploadView

from . import views

app_name = "researches"

urlpatterns = [
    path("", views.ResearchListView.as_view(), name="list"),
    path("mine/", views.MyResearchListView.as_view(), name="mine"),
    path("new/", views.ResearchCreateView.as_view(), name="create"),
    path("statistics/", views.StatisticsView.as_view(), name="statistics"),
    path("<slug:slug>/", views.ResearchDetailView.as_view(), name="detail"),
    path(
        "<slug:slug>/edit/", views.ResearchUpdateView.as_view(), name="update"
    ),
    path("<slug:slug>/upload/", FileUploadView.as_view(), name="upload"),
]
