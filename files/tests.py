import pytest
from django.core.files.uploadedfile import SimpleUploadedFile
from django.urls import reverse

from .models import ResearchFile


def test_extension_is_detected_from_name(research_file):
    assert research_file.extension == "csv"


def test_generated_field_is_large(research_file):
    research_file.refresh_from_db()
    assert research_file.is_large is False
    research_file.size_kb = 20000
    research_file.save()
    research_file.refresh_from_db()
    assert research_file.is_large is True


def test_status_methods_and_queryset(research_file):
    assert ResearchFile.objects.active().count() == 1
    research_file.archive()
    assert ResearchFile.objects.archived().count() == 1
    research_file.mark_deleted()
    assert ResearchFile.objects.deleted().count() == 1
    research_file.restore()
    assert research_file.is_active


def test_name_taken_ignores_deleted_files(research_file):
    research = research_file.research
    assert ResearchFile.objects.name_taken(research, "measurements.csv")
    research_file.mark_deleted()
    assert not ResearchFile.objects.name_taken(research, "measurements.csv")


def test_file_list_filters_by_status(client, research_file):
    response = client.get(reverse("files:list"), {"status": "deleted"})
    assert response.context["page_obj"].paginator.count == 0


def test_file_search_by_type(client, research_file):
    response = client.get(reverse("files:search"), {"ext": "csv"})
    assert list(response.context["files"]) == [research_file]


# ---------- ПР11: загрузка файлов и смена статуса ----------


@pytest.fixture
def media(settings, tmp_path):
    settings.MEDIA_ROOT = tmp_path
    return tmp_path


def upload(client, research, name, content=b"a,b\n1,2\n"):
    url = reverse("researches:upload", args=[research.slug])
    return client.post(url, {"file": SimpleUploadedFile(name, content)})


def test_upload_creates_file_with_metadata(owner_client, research, media):
    response = upload(owner_client, research, "results.csv", b"x" * 3000)
    file = ResearchFile.objects.get(name="results.csv")
    assert response.status_code == 302
    assert file.extension == "csv"
    assert file.size_kb == 3
    assert file.file.name.endswith(".csv")


def test_upload_rejects_wrong_format(owner_client, research, media):
    response = upload(owner_client, research, "virus.exe")
    assert "file" in response.context["form"].errors


def test_upload_rejects_empty_file(owner_client, research, media):
    response = upload(owner_client, research, "empty.csv", b"")
    assert "file" in response.context["form"].errors


def test_upload_rejects_duplicate_name(owner_client, research_file, media):
    response = upload(owner_client, research_file.research, "measurements.csv")
    assert "уже есть файл" in str(response.context["form"].errors)


def test_status_change_requires_post(owner_client, research_file):
    url = reverse("files:status", args=[research_file.pk])
    assert owner_client.get(url).status_code == 405
    owner_client.post(url, {"status": "archived"})
    research_file.refresh_from_db()
    assert research_file.status == ResearchFile.Status.ARCHIVED


def test_cyrillic_file_names_compared_case_insensitive(research):
    ResearchFile.objects.create(research=research, name="Отчёт.pdf", size_kb=5)
    assert ResearchFile.objects.name_taken(research, "ОТЧЁТ.PDF")


def test_restore_blocked_when_name_taken(owner_client, research_file, media):
    research_file.mark_deleted()
    upload(owner_client, research_file.research, "Measurements.CSV")
    owner_client.post(
        reverse("files:status", args=[research_file.pk]),
        {"status": "active"},
    )
    research_file.refresh_from_db()
    assert research_file.status == ResearchFile.Status.DELETED
