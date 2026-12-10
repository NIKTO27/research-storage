"""ПР13: классовые представления, пагинация и примесь DataMixin."""
from datetime import date

import pytest
from django.urls import resolve, reverse
from django.views.generic import (
    CreateView, DetailView, ListView, TemplateView, UpdateView,
)

from research_service.utils import DataMixin
from researches.models import Research


@pytest.mark.parametrize("url, base", [
    ("/", TemplateView),
    ("/researches/", ListView),
    ("/researches/new/", CreateView),
    ("/researches/statistics/", TemplateView),
    ("/files/", ListView),
    ("/authors/", ListView),
    ("/categories/", ListView),
])
def test_routes_use_class_based_views(url, base):
    assert issubclass(resolve(url).func.view_class, base)


def test_detail_and_update_routes(research):
    detail = resolve(research.get_absolute_url()).func.view_class
    update = resolve(
        reverse("researches:update", args=[research.slug])
    ).func.view_class
    assert issubclass(detail, DetailView)
    assert issubclass(update, UpdateView)
    assert issubclass(detail, DataMixin) and issubclass(update, DataMixin)


@pytest.fixture
def many_researches(category, author):
    return [
        Research.objects.create(
            title=f"Опыт номер {i:02d}",
            category=category,
            author=author,
            research_date=date(2026, 1, i + 1),
        )
        for i in range(8)
    ]


def test_list_paginated_by_mixin(client, many_researches):
    response = client.get(reverse("researches:list"))
    page = response.context["page_obj"]
    assert response.context["is_paginated"]
    assert len(page) == 6 and page.paginator.num_pages == 2
    assert response.context["researches_total"] == 8


def test_pagination_keeps_filter(client, many_researches):
    url = reverse("researches:list")
    response = client.get(url, {"q": "опыт", "sort": "old", "page": 2})
    assert response.context["page_obj"].number == 2
    html = response.content.decode()
    assert "?q=%D0%BE%D0%BF%D1%8B%D1%82&amp;sort=old&amp;page=1" in html


def test_page_out_of_range_is_404(client, many_researches):
    assert client.get(reverse("researches:list"), {"page": 99}).status_code \
        == 404


def test_titles_from_mixin(owner_client, research):
    pages = {
        reverse("researches:list"): "Исследования",
        research.get_absolute_url(): research.title,
        reverse("researches:create"): "Новое исследование",
        reverse("researches:update", args=[research.slug]):
            "Редактирование исследования",
    }
    for url, title in pages.items():
        response = owner_client.get(url)
        assert response.context["title"] == title
        assert f"<title>{title} – Хранилище исследований</title>" in \
            response.content.decode()


def test_titles_do_not_leak_between_views(client, research):
    client.get(reverse("researches:list"))
    response = client.get(reverse("researches:statistics"))
    assert response.context["title"] == "Статистика хранилища"
    assert "title" not in client.get("/").context


def test_update_view_form_bound_to_object(owner_client, research):
    response = owner_client.get(
        reverse("researches:update", args=[research.slug])
    )
    form = response.context["form"]
    assert form.instance == research
    assert form.initial["title"] == research.title
    assert response.context["research"] == research


def test_create_view_shows_success_message(owner_client, category):
    response = owner_client.post(reverse("researches:create"), {
        "title": "Новый эксперимент",
        "category": category.pk,
        "research_date": "2026-02-01",
    }, follow=True)
    assert "Исследование «Новый эксперимент» создано." in \
        response.content.decode()


def test_upload_view_unknown_research_404(owner_client):
    assert owner_client.get("/researches/net/upload/").status_code == 404
