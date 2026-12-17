"""Маршруты приложения researches: reverse() и соответствие классам."""
import pytest
from django.urls import resolve, reverse

from files.views import FileUploadView
from researches import views


@pytest.mark.parametrize("name, url, view", [
    ("researches:list", "/researches/", views.ResearchListView),
    ("researches:mine", "/researches/mine/", views.MyResearchListView),
    ("researches:create", "/researches/new/", views.ResearchCreateView),
    ("researches:statistics", "/researches/statistics/",
     views.StatisticsView),
])
def test_static_routes(name, url, view):
    assert reverse(name) == url
    assert resolve(url).func.view_class is view


@pytest.mark.parametrize("name, suffix, view", [
    ("researches:detail", "", views.ResearchDetailView),
    ("researches:update", "edit/", views.ResearchUpdateView),
    ("researches:upload", "upload/", FileUploadView),
])
def test_routes_with_slug(name, suffix, view):
    url = reverse(name, args=["rost-bakterii-1"])
    assert url == f"/researches/rost-bakterii-1/{suffix}"
    match = resolve(url)
    assert match.func.view_class is view
    assert match.kwargs == {"slug": "rost-bakterii-1"}


def test_static_routes_win_over_slug():
    # «mine» и «statistics» объявлены раньше <slug:slug>/.
    assert resolve("/researches/mine/").url_name == "mine"
    assert resolve("/researches/statistics/").url_name == "statistics"
