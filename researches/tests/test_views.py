"""Представления исследований: списки, карточка, создание, редактирование,
разграничение доступа."""
from datetime import date

import pytest
from django.urls import reverse

from research_service.utils import DataMixin
from researches.models import Research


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


# ---------- список ----------

def test_list_opens_for_anonymous(client, research, other_research):
    response = client.get(reverse("researches:list"))
    assert response.status_code == 200
    assert set(response.context["page_obj"]) == {research, other_research}
    assert response.context["title"] == "Исследования"


def test_list_paginated(client, many_researches):
    response = client.get(reverse("researches:list"))
    page = response.context["page_obj"]
    assert response.context["is_paginated"]
    assert len(page) == 6 and page.paginator.num_pages == 2
    assert response.context["researches_total"] == 8


def test_pagination_keeps_filter(client, many_researches):
    url = reverse("researches:list")
    response = client.get(url, {"q": "опыт", "sort": "old", "page": 2})
    assert response.context["page_obj"].number == 2
    assert "?q=%D0%BE%D0%BF%D1%8B%D1%82&amp;sort=old&amp;page=1" in \
        response.content.decode()


def test_page_out_of_range_is_404(client, many_researches):
    response = client.get(reverse("researches:list"), {"page": 99})
    assert response.status_code == 404


def test_search_is_case_insensitive_for_cyrillic(client, research):
    response = client.get(reverse("researches:list"), {"q": "ТЕМПЕРАТУР"})
    assert list(response.context["page_obj"]) == [research]


def test_filter_by_author(client, research, other_research):
    response = client.get(
        reverse("researches:list"), {"author": other_research.author.pk}
    )
    assert list(response.context["page_obj"]) == [other_research]


def test_invalid_filter_does_not_crash(client, research):
    response = client.get(reverse("researches:list"), {"author": "abc"})
    assert response.status_code == 200
    assert "author" in response.context["form"].errors


# ---------- «Мои исследования» ----------

def test_mine_shows_only_own(owner_client, research, other_research):
    Research.objects.create(
        title="Второе исследование Анны",
        category=research.category,
        author=research.author,
        research_date=date(2026, 1, 1),
    )
    response = owner_client.get(reverse("researches:mine"))
    shown = list(response.context["page_obj"])
    assert response.status_code == 200
    assert len(shown) == 2
    assert research in shown and other_research not in shown
    assert "author" not in response.context["form"].fields


def test_mine_for_second_user(other_client, research, other_research):
    response = other_client.get(reverse("researches:mine"))
    assert list(response.context["page_obj"]) == [other_research]


def test_filters_cannot_reveal_foreign(owner_client, research, other_research):
    response = owner_client.get(
        reverse("researches:mine"), {"author": other_research.author.pk}
    )
    assert list(response.context["page_obj"]) == [research]


# ---------- карточка ----------

def test_detail(client, research, research_file):
    response = client.get(research.get_absolute_url())
    assert response.status_code == 200
    assert response.context["research"] == research
    assert list(response.context["files"]) == [research_file]
    html = response.content.decode()
    assert research.category.name in html and research.author.name in html


def test_detail_unknown_slug_404(client, db):
    assert client.get("/researches/net-takogo/").status_code == 404


def test_edit_buttons_only_for_owner(owner_client, other_client, research):
    url = research.get_absolute_url()
    assert "Редактировать" in owner_client.get(url).content.decode()
    assert "Редактировать" not in other_client.get(url).content.decode()


# ---------- создание ----------

def test_create_research(owner_client, author, research_form_data):
    response = owner_client.post(
        reverse("researches:create"), research_form_data
    )
    created = Research.objects.get(title="Новое исследование почвы")
    assert response.status_code == 302
    assert response.url == created.get_absolute_url()
    assert created.author == author


def test_create_get_shows_empty_form(owner_client, db):
    response = owner_client.get(reverse("researches:create"))
    assert response.status_code == 200
    assert not response.context["form"].is_bound


def test_create_invalid_keeps_data(owner_client, research_form_data):
    research_form_data["research_date"] = "2999-01-01"
    response = owner_client.post(
        reverse("researches:create"), research_form_data
    )
    assert response.status_code == 200
    assert response.context["form"].data["title"] == \
        "Новое исследование почвы"
    assert not Research.objects.exists()


def test_owner_assigned_on_server(owner_client, author, other_user,
                                  research_form_data):
    research_form_data["author"] = other_user.author.pk
    owner_client.post(reverse("researches:create"), research_form_data)
    assert Research.objects.get().author == author


def test_create_success_message(owner_client, research_form_data):
    response = owner_client.post(
        reverse("researches:create"), research_form_data, follow=True
    )
    assert "Исследование «Новое исследование почвы» создано." in \
        response.content.decode()


# ---------- редактирование ----------

def test_update_form_bound_to_object(owner_client, research):
    response = owner_client.get(
        reverse("researches:update", args=[research.slug])
    )
    assert response.context["form"].instance == research
    assert response.context["research"] == research


def test_update_changes_existing_object(owner_client, research,
                                        other_category, research_form_data):
    research_form_data.update(
        title="Рост бактерий при 37 °C",
        category=other_category.pk,
        research_date="2026-03-20",
    )
    response = owner_client.post(
        reverse("researches:update", args=[research.slug]),
        research_form_data,
    )
    assert response.status_code == 302
    assert Research.objects.count() == 1
    research.refresh_from_db()
    assert research.title == "Рост бактерий при 37 °C"
    assert research.category == other_category
    assert research.research_date == date(2026, 3, 20)
    assert research.author.user.username == "anna"


def test_update_keeps_own_title(owner_client, research, research_form_data):
    research_form_data["title"] = research.title
    response = owner_client.post(
        reverse("researches:update", args=[research.slug]),
        research_form_data,
    )
    assert response.status_code == 302


# ---------- доступ ----------

@pytest.mark.parametrize("name", ["researches:create", "researches:mine"])
def test_anonymous_redirected_to_login(client, db, name):
    url = reverse(name)
    response = client.get(url)
    assert response.status_code == 302
    assert response.url == f"{reverse('users:login')}?next={url}"


def test_anonymous_cannot_edit(client, research):
    url = reverse("researches:update", args=[research.slug])
    response = client.get(url)
    assert response.status_code == 302
    assert response.url.startswith(reverse("users:login"))


def test_foreign_research_edit_404(owner_client, other_research,
                                   research_form_data):
    url = reverse("researches:update", args=[other_research.slug])
    assert owner_client.get(url).status_code == 404
    research_form_data["title"] = "Взломано"
    assert owner_client.post(url, research_form_data).status_code == 404
    other_research.refresh_from_db()
    assert other_research.title == "Миграция птиц"


def test_moderator_can_edit_foreign(moderator_client, research,
                                    research_form_data):
    research_form_data["title"] = "Исправлено модератором"
    response = moderator_client.post(
        reverse("researches:update", args=[research.slug]),
        research_form_data,
    )
    assert response.status_code == 302
    research.refresh_from_db()
    assert research.title == "Исправлено модератором"
    assert research.author.user.username == "anna"


def test_user_without_author_sent_to_profile(admin_client):
    response = admin_client.get(reverse("researches:create"))
    assert response.url == reverse("users:profile")


# ---------- заголовки из DataMixin ----------

def test_views_use_data_mixin():
    for view in (
        "ResearchListView", "ResearchDetailView", "ResearchCreateView",
        "ResearchUpdateView", "StatisticsView",
    ):
        from researches import views
        assert issubclass(getattr(views, view), DataMixin)


def test_titles_in_tab(owner_client, research):
    pages = {
        reverse("researches:list"): "Исследования",
        research.get_absolute_url(): research.title,
        reverse("researches:create"): "Новое исследование",
        reverse("researches:update", args=[research.slug]):
            "Редактирование исследования",
    }
    for url, title in pages.items():
        html = owner_client.get(url).content.decode()
        assert f"<title>{title} – Хранилище исследований</title>" in html


def test_titles_do_not_leak_between_views(client, research):
    client.get(reverse("researches:list"))
    response = client.get(reverse("researches:statistics"))
    assert response.context["title"] == "Статистика хранилища"
    assert "title" not in client.get("/").context
