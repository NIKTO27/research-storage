"""Модель Research: создание, связи, slug, права изменения."""
from datetime import date

import pytest
from django.db.models import ProtectedError

from files.models import ResearchFile
from researches.models import Research


def test_create_research_with_relations(category, author):
    research = Research.objects.create(
        title="Рост бактерий",
        description="Влияние температуры",
        category=category,
        author=author,
        research_date=date(2026, 3, 15),
    )
    saved = Research.objects.get(pk=research.pk)
    assert saved.title == "Рост бактерий"
    assert saved.research_date == date(2026, 3, 15)
    assert saved.category == category
    assert saved.author == author
    assert list(category.researches.all()) == [saved]
    assert list(author.researches.all()) == [saved]
    assert str(saved) == "Рост бактерий"


def test_research_file_relation(research, research_file):
    assert research_file.research == research
    assert list(research.files.all()) == [research_file]


def test_slug_is_transliterated_and_stable(research):
    assert research.slug == f"rost-bakterii-{research.pk}"
    research.title = "Другое название"
    research.save()
    research.refresh_from_db()
    assert research.slug == f"rost-bakterii-{research.pk}"


def test_get_absolute_url(research):
    assert research.get_absolute_url() == f"/researches/{research.slug}/"


def test_files_deleted_with_research(research_file):
    research_file.research.delete()
    assert not ResearchFile.objects.exists()


def test_category_with_researches_is_protected(research):
    with pytest.raises(ProtectedError):
        research.category.delete()


def test_is_editable_by(research, user, other_user, moderator):
    from django.contrib.auth.models import AnonymousUser

    assert research.is_editable_by(user)
    assert not research.is_editable_by(other_user)
    assert research.is_editable_by(moderator)
    assert not research.is_editable_by(AnonymousUser())
