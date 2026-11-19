from django.urls import path

from . import views

app_name = "researches"

urlpatterns = [
    path("", views.research_list, name="list"),
    path("statistics/", views.statistics, name="statistics"),
    path("<int:research_id>/", views.research_detail, name="detail"),
]
