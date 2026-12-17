"""Категории: модель, маршруты, список, карточка."""
from django.urls import resolve, reverse

from categories import views


def test_category_model(category, research):
    assert str(category) == "Биология"
    assert list(category.researches.all()) == [research]


def test_routes():
    assert reverse("categories:list") == "/categories/"
    assert reverse("categories:detail", args=[2]) == "/categories/2/"
    assert resolve("/categories/").func.view_class is \
        views.CategoryListView
    assert resolve("/categories/2/").func.view_class is \
        views.CategoryDetailView


def test_list(client, research, other_category):
    response = client.get(reverse("categories:list"))
    counts = {c.name: c.researches_count
              for c in response.context["categories"]}
    assert counts == {"Биология": 1, "Физика": 0}


def test_detail(client, category, research, other_research):
    response = client.get(reverse("categories:detail", args=[category.pk]))
    assert response.context["category"] == category
    assert set(response.context["researches"]) == {research, other_research}


def test_detail_404(client, db):
    assert client.get(reverse("categories:detail", args=[999])) \
        .status_code == 404
