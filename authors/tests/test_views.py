"""Авторы: модель, маршруты, список с поиском, карточка."""
from django.urls import resolve, reverse

from authors import views
from authors.models import Author


def test_author_model(author, research):
    assert str(author) == "Анна Смирнова"
    assert list(author.researches.all()) == [research]


def test_routes():
    assert reverse("authors:list") == "/authors/"
    assert reverse("authors:detail", args=[3]) == "/authors/3/"
    assert resolve("/authors/").func.view_class is views.AuthorListView
    assert resolve("/authors/3/").func.view_class is views.AuthorDetailView


def test_list_with_counters(client, research_file, other_user):
    response = client.get(reverse("authors:list"))
    authors = {a.name: a for a in response.context["authors"]}
    assert response.status_code == 200
    assert authors["Анна Смирнова"].researches_count == 1
    assert authors["Анна Смирнова"].files_count == 1
    assert authors["Борис Орлов"].researches_count == 0


def test_list_search(client, author, other_user):
    response = client.get(reverse("authors:list"), {"q": "БОРИС"})
    assert [a.name for a in response.context["authors"]] == ["Борис Орлов"]


def test_detail(client, author, research):
    response = client.get(reverse("authors:detail", args=[author.pk]))
    assert response.context["author"] == author
    assert list(response.context["author"].researches.all()) == [research]
    assert response.context["title"] == "Анна Смирнова"


def test_detail_404(client, db):
    assert client.get(reverse("authors:detail", args=[999])).status_code \
        == 404


def test_authors_without_account_are_listed(client, db):
    Author.objects.create(name="Старый автор", email="old@ex.com")
    response = client.get(reverse("authors:list"))
    assert response.context["paginator"].count == 1
