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
