"""Представления файлов: списки, карточка, загрузка, смена статуса, доступ."""
import pytest
from django.core.files.uploadedfile import SimpleUploadedFile
from django.urls import resolve, reverse

from files import views
from files.models import ResearchFile

Status = ResearchFile.Status


def status_url(file):
    return reverse("files:status", args=[file.pk])


def upload(browser, research, name, content=b"a,b\n1,2\n"):
    url = reverse("researches:upload", args=[research.slug])
    return browser.post(url, {"file": SimpleUploadedFile(name, content)})


# ---------- маршруты ----------

@pytest.mark.parametrize("name, args, url, view", [
    ("files:list", [], "/files/", views.FileListView),
    ("files:search", [], "/files/search/", views.FileSearchView),
    ("files:detail", [7], "/files/7/", views.FileDetailView),
])
def test_routes(name, args, url, view):
    assert reverse(name, args=args) == url
    assert resolve(url).func.view_class is view


def test_status_route():
    assert reverse("files:status", args=[7]) == "/files/7/status/"
    assert resolve("/files/7/status/").func is views.file_change_status


# ---------- списки и карточка ----------

def test_list_shows_active_by_default(client, files_by_status):
    response = client.get(reverse("files:list"))
    assert response.status_code == 200
    assert list(response.context["page_obj"]) == [files_by_status["active"]]


@pytest.mark.parametrize("status", Status.values)
def test_list_filter_by_status(client, files_by_status, status):
    response = client.get(reverse("files:list"), {"status": status})
    assert list(response.context["page_obj"]) == [files_by_status[status]]


def test_search_by_type(client, research_file):
    response = client.get(reverse("files:search"), {"ext": "csv"})
    assert list(response.context["files"]) == [research_file]


def test_detail(client, research_file):
    response = client.get(reverse("files:detail", args=[research_file.pk]))
    assert response.status_code == 200
    assert response.context["file"] == research_file
    assert research_file.research.title in response.content.decode()


def test_detail_unknown_404(client, db):
    assert client.get(reverse("files:detail", args=[999])).status_code \
        == 404


# ---------- загрузка ----------

def test_upload_by_owner(owner_client, research, media):
    response = upload(owner_client, research, "results.csv", b"x" * 3000)
    assert response.status_code == 302
    assert response.url == research.get_absolute_url()
    file = ResearchFile.objects.get(name="results.csv")
    assert file.research == research and file.size_kb == 3


def test_upload_invalid_shows_errors(owner_client, research, media):
    response = upload(owner_client, research, "virus.exe")
    assert response.status_code == 200
    assert "file" in response.context["form"].errors
    assert not ResearchFile.objects.exists()


def test_upload_anonymous_redirected(client, research, media):
    response = upload(client, research, "results.csv")
    assert response.status_code == 302
    assert response.url.startswith(reverse("users:login"))
    assert not ResearchFile.objects.exists()


def test_upload_to_foreign_research_404(owner_client, other_research, media):
    assert upload(owner_client, other_research, "x.csv").status_code == 404
    assert not ResearchFile.objects.exists()


# ---------- смена статуса («отмена») ----------

def test_post_changes_status(owner_client, research_file):
    response = owner_client.post(status_url(research_file),
                                 {"status": Status.ARCHIVED})
    assert response.status_code == 302
    research_file.refresh_from_db()
    assert research_file.status == Status.ARCHIVED


def test_get_not_allowed(owner_client, research_file):
    response = owner_client.get(status_url(research_file),
                                {"status": Status.DELETED})
    assert response.status_code == 405
    research_file.refresh_from_db()
    assert research_file.status == Status.ACTIVE


def test_anonymous_cannot_change_status(client, research_file):
    response = client.post(status_url(research_file),
                           {"status": Status.DELETED})
    assert response.status_code == 302
    assert response.url.startswith(reverse("users:login"))
    research_file.refresh_from_db()
    assert research_file.status == Status.ACTIVE


def test_foreign_file_status_404(owner_client, other_file):
    response = owner_client.post(status_url(other_file),
                                 {"status": Status.DELETED})
    assert response.status_code == 404
    other_file.refresh_from_db()
    assert other_file.status == Status.ACTIVE


def test_unknown_file_status_404(owner_client):
    response = owner_client.post(reverse("files:status", args=[999]),
                                 {"status": Status.DELETED})
    assert response.status_code == 404


def test_moderator_changes_foreign_status(moderator_client, research_file):
    moderator_client.post(status_url(research_file),
                          {"status": Status.ARCHIVED})
    research_file.refresh_from_db()
    assert research_file.status == Status.ARCHIVED


def test_invalid_status_ignored(owner_client, research_file):
    response = owner_client.post(status_url(research_file),
                                 {"status": "removed"}, follow=True)
    assert "Некорректный статус" in response.content.decode()
    research_file.refresh_from_db()
    assert research_file.status == Status.ACTIVE


@pytest.mark.parametrize("status", [Status.ARCHIVED, Status.DELETED])
def test_repeated_status_change_is_noop(owner_client, research, status):
    file = ResearchFile.objects.create(
        research=research, name="old.csv", size_kb=1, status=status,
    )
    response = owner_client.post(status_url(file), {"status": status},
                                 follow=True)
    assert response.status_code == 200
    assert "уже имеет статус" in response.content.decode()
    file.refresh_from_db()
    assert file.status == status


def test_restore_blocked_when_name_taken(owner_client, research_file, media):
    research_file.mark_deleted()
    upload(owner_client, research_file.research, "Measurements.CSV")
    owner_client.post(status_url(research_file), {"status": Status.ACTIVE})
    research_file.refresh_from_db()
    assert research_file.status == Status.DELETED


def test_redirect_to_next_inside_site(owner_client, research_file):
    response = owner_client.post(status_url(research_file), {
        "status": Status.ARCHIVED, "next": "/files/?status=archived",
    })
    assert response.url == "/files/?status=archived"


def test_redirect_to_external_next_blocked(owner_client, research_file):
    response = owner_client.post(status_url(research_file), {
        "status": Status.ARCHIVED, "next": "https://evil.example.com/",
    })
    assert response.url == research_file.get_absolute_url()
