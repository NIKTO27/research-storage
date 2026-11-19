import pytest
from django.contrib.auth import get_user_model

ADMIN_PAGES = [
    "/admin/",
    "/admin/researches/research/",
    "/admin/researches/research/add/",
    "/admin/files/researchfile/",
    "/admin/files/researchfile/add/",
    "/admin/authors/author/",
    "/admin/categories/category/",
]


@pytest.fixture
def admin_client(client, db):
    admin = get_user_model().objects.create_superuser(
        "admin", "admin@example.com", "pass12345",
    )
    client.force_login(admin)
    return client


@pytest.mark.parametrize("url", ADMIN_PAGES)
def test_admin_pages_open(admin_client, research_file, url):
    assert admin_client.get(url).status_code == 200


def test_context_processor(client, research_file):
    response = client.get("/")
    assert response.context["site_name"].startswith("Хранилище")
    assert response.context["storage_files_count"] == 1
