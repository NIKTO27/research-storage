from django.urls import reverse

from files.models import ResearchFile

from .models import Research


def test_slug_is_transliterated(research):
    assert research.slug == f"rost-bakterii-{research.pk}"
    assert research.get_absolute_url() == f"/researches/{research.slug}/"


def test_with_file_stats_counts_only_active(research_file):
    ResearchFile.objects.create(
        research=research_file.research, name="old.txt", size_kb=10,
        status=ResearchFile.Status.DELETED,
    )
    research = Research.objects.with_file_stats().get()
    assert research.files_count == 1
    assert research.files_size == 2048


def test_without_files(research, research_file):
    assert not Research.objects.without_files().exists()
    research_file.archive()
    assert Research.objects.without_files().exists()


def test_detail_page_by_slug(client, research):
    response = client.get(research.get_absolute_url())
    assert response.status_code == 200
    assert "Рост бактерий" in response.content.decode()


def test_search_is_case_insensitive_for_cyrillic(client, research):
    response = client.get(reverse("researches:list"), {"q": "ТЕМПЕРАТУР"})
    assert list(response.context["page_obj"]) == [research]


def test_unknown_research_returns_404(client, db):
    assert client.get("/researches/net-takogo/").status_code == 404


def test_statistics_page(client, research_file):
    research_file.archive()
    totals = client.get(reverse("researches:statistics")).context["totals"]
    assert totals["files_archived"] == 1
    assert totals["files_active"] == 0
