"""Главная страница, страница 404, контекстный процессор, админ-зона."""
import pytest
from django.urls import resolve, reverse

from homepage.views import HomePageView

ADMIN_PAGES = [
    "/admin/",
    "/admin/researches/research/",
    "/admin/researches/research/add/",
    "/admin/files/researchfile/",
    "/admin/files/researchfile/add/",
    "/admin/authors/author/",
    "/admin/categories/category/",
    "/admin/users/user/",
    "/admin/users/user/add/",
    "/admin/auth/group/",
]


def test_homepage_route():
    assert reverse("homepage:index") == "/"
    assert resolve("/").func.view_class is HomePageView


def test_homepage_opens(client, db):
    response = client.get("/")
    assert response.status_code == 200
    assert "homepage/index.html" in [t.name for t in response.templates]


def test_homepage_counters(client, research_file, files_by_status):
    context = client.get("/").context
    assert context["researches_count"] == 1
    assert context["files_count"] == 2
    assert context["authors_count"] == 1
    assert list(context["latest_files"])[0].status == "active"


def test_context_processor(client, research_file):
    response = client.get("/")
    assert response.context["site_name"].startswith("Хранилище")
    assert response.context["storage_files_count"] == 1
    assert response.context["storage_used_bytes"] == 2048 * 1024


def test_custom_404_page(client, db, settings):
    settings.DEBUG = False
    response = client.get("/net-takoi-stranitsy/")
    assert response.status_code == 404
    assert "404.html" in [t.name for t in response.templates]


@pytest.mark.parametrize("url", ADMIN_PAGES)
def test_admin_pages_open(admin_client, research_file, url):
    assert admin_client.get(url).status_code == 200


def test_admin_requires_staff(owner_client):
    response = owner_client.get("/admin/")
    assert response.status_code == 302
    assert "/admin/login/" in response.url
