"""Модель ResearchFile: создание, связи, формат, GeneratedField, статусы."""
import pytest
from django.core.exceptions import ValidationError

from files.models import ResearchFile


def test_create_file(research):
    file = ResearchFile.objects.create(
        research=research, name="Report.PDF", size_kb=300,
    )
    saved = ResearchFile.objects.get(pk=file.pk)
    assert saved.research == research
    assert saved.name == "Report.PDF"
    assert saved.extension == "pdf"
    assert saved.status == ResearchFile.Status.ACTIVE
    assert saved.uploaded_at is not None
    assert str(saved) == "Report.PDF"


def test_extension_follows_name(research_file):
    research_file.name = "data.xlsx"
    research_file.save()
    research_file.refresh_from_db()
    assert research_file.extension == "xlsx"


@pytest.mark.parametrize("size_kb, expected", [
    (10239, False),
    (10240, True),
    (20000, True),
])
def test_generated_field_is_large(research, size_kb, expected):
    file = ResearchFile.objects.create(
        research=research, name="big.zip", size_kb=size_kb,
    )
    file.refresh_from_db()
    assert file.is_large is expected


@pytest.mark.parametrize("size_kb", [0, 51201])
def test_size_validators(research, size_kb):
    file = ResearchFile(research=research, name="x.csv", size_kb=size_kb)
    with pytest.raises(ValidationError):
        file.full_clean()


def test_status_methods_keep_record(research_file):
    research_file.archive()
    research_file.refresh_from_db()
    assert research_file.status == ResearchFile.Status.ARCHIVED
    research_file.mark_deleted()
    research_file.refresh_from_db()
    assert research_file.status == ResearchFile.Status.DELETED
    assert ResearchFile.objects.filter(pk=research_file.pk).exists()
    research_file.restore()
    assert research_file.is_active
