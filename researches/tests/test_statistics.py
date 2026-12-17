"""Страница статистики хранилища."""
from django.urls import reverse


def test_statistics_opens(client, owner_client, files_by_status):
    for browser in (client, owner_client):
        assert browser.get(reverse("researches:statistics")).status_code \
            == 200


def test_statistics_totals_by_status(client, files_by_status):
    totals = client.get(reverse("researches:statistics")).context["totals"]
    assert totals["files_total"] == 3
    assert totals["files_active"] == 1
    assert totals["files_archived"] == 1
    assert totals["files_deleted"] == 1
    assert totals["total_kb"] == 10


def test_statistics_by_category_and_author(client, research, other_research):
    context = client.get(reverse("researches:statistics")).context
    by_category = {c.name: c.researches_count for c in context["by_category"]}
    by_author = {a.name: a.researches_count for a in context["by_author"]}
    assert by_category["Биология"] == 2
    assert by_author == {"Анна Смирнова": 1, "Борис Орлов": 1}


def test_researches_without_files(client, research, research_file,
                                  other_research):
    context = client.get(reverse("researches:statistics")).context
    assert list(context["without_files"]) == [other_research]
