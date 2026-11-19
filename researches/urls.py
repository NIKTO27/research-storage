from django.urls import path

from . import views

app_name = "researches"

urlpatterns = [
    path("", views.research_list, name="list"),
    path("statistics/", views.statistics, name="statistics"),
    path("<slug:slug>/", views.research_detail, name="detail"),
]
