from django.urls import path

from . import views

app_name = "categories"

urlpatterns = [
    path("", views.CategoryListView.as_view(), name="list"),
    path(
        "<int:category_id>/", views.CategoryDetailView.as_view(), name="detail"
    ),
]
