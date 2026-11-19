"""Корневые маршруты сервиса хранения результатов исследований."""
from django.contrib import admin
from django.urls import include, path

urlpatterns = [
    path("admin/", admin.site.urls),
    path("", include("homepage.urls")),
    path("researches/", include("researches.urls")),
    path("files/", include("files.urls")),
    path("authors/", include("authors.urls")),
    path("categories/", include("categories.urls")),
]

handler404 = "homepage.views.page_not_found"
