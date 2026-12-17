"""Формы файлов: загрузка с проверками и смена статуса."""
import pytest
from django.core.files.uploadedfile import SimpleUploadedFile

from files.forms import FileStatusForm, FileUploadForm
from files.models import MAX_FILE_SIZE_KB, ResearchFile


def upload_form(research, name, content=b"a,b\n1,2\n"):
    return FileUploadForm(
        data={},
        files={"file": SimpleUploadedFile(name, content)},
        research=research,
    )


def test_valid_upload_saves_metadata(research, media):
    form = upload_form(research, "results.csv", b"x" * 3000)
    assert form.is_valid(), form.errors
    file = form.save()
    assert file.research == research
    assert file.name == "results.csv"
    assert file.extension == "csv"
    assert file.size_kb == 3


@pytest.mark.parametrize("name, content, message", [
    ("virus.exe", b"MZ", "не поддерживается"),
    ("noext", b"data", "без расширения"),
    ("empty.csv", b"", "пуст"),
])
def test_invalid_upload(research, media, name, content, message):
    form = upload_form(research, name, content)
    assert not form.is_valid()
    assert message in form.errors["file"][0]


def test_too_large_upload(research, media):
    content = b"x" * (MAX_FILE_SIZE_KB * 1024 + 1)
    form = upload_form(research, "huge.zip", content)
    assert not form.is_valid()
    assert "больше" in form.errors["file"][0]


def test_file_required(research):
    form = FileUploadForm(data={}, files={}, research=research)
    assert not form.is_valid()
    assert "file" in form.errors


def test_duplicate_name_rejected(research_file, media):
    form = upload_form(research_file.research, "MEASUREMENTS.csv")
    assert not form.is_valid()
    assert "уже есть файл" in form.errors["file"][0]


def test_name_free_after_deleting_old_file(research_file, media):
    research_file.mark_deleted()
    form = upload_form(research_file.research, "measurements.csv")
    assert form.is_valid(), form.errors


def test_same_name_in_other_research(research_file, other_research, media):
    assert upload_form(other_research, "measurements.csv").is_valid()


@pytest.mark.parametrize("status, valid", [
    *[(value, True) for value in ResearchFile.Status.values],
    ("removed", False),
    ("", False),
])
def test_status_form(status, valid):
    assert FileStatusForm({"status": status}).is_valid() is valid
