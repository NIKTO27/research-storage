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


# ---------- ПР11: формы ----------

def form_data(research, **changes):
    data = {
        "title": "Новое исследование почвы",
        "description": "",
        "category": research.category.pk,
        "research_date": "2025-05-01",
    }
    data.update(changes)
    return data


def test_filter_form_rejects_reversed_period(client, research):
    response = client.get(
        reverse("researches:list"),
        {"date_from": "2026-01-01", "date_to": "2025-01-01"},
    )
    form = response.context["form"]
    assert form.non_field_errors()
    assert response.context["page_obj"].paginator.count == 1


def test_filter_form_invalid_author_does_not_crash(client, research):
    response = client.get(reverse("researches:list"), {"author": "abc"})
    assert response.status_code == 200
    assert "author" in response.context["form"].errors


def test_create_research(owner_client, research):
    response = owner_client.post(
        reverse("researches:create"), form_data(research)
    )
    created = Research.objects.get(title="Новое исследование почвы")
    assert response.status_code == 302
    assert response.url == created.get_absolute_url()


def test_future_date_rejected(owner_client, research):
    from datetime import timedelta

    from django.utils import timezone

    tomorrow = timezone.localdate() + timedelta(days=1)
    response = owner_client.post(
        reverse("researches:create"),
        form_data(research, research_date=tomorrow.isoformat()),
    )
    assert "research_date" in response.context["form"].errors


def test_duplicate_title_for_author_rejected(owner_client, research):
    response = owner_client.post(
        reverse("researches:create"),
        form_data(research, title="  РОСТ   бактерий "),
    )
    assert "уже есть исследование" in str(
        response.context["form"].non_field_errors()
    )


def test_edit_keeps_own_title(owner_client, research):
    url = reverse("researches:update", args=[research.slug])
    response = owner_client.post(
        url, form_data(research, title="Рост бактерий")
    )
    assert response.status_code == 302
    assert response.url == research.get_absolute_url()
