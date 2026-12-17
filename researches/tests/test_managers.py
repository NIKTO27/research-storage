"""Методы ResearchQuerySet."""
import pytest
from django.contrib.auth.models import AnonymousUser

from files.models import ResearchFile
from researches.models import Research


def test_with_file_stats_counts_only_active(research, files_by_status):
    research = Research.objects.with_file_stats().get(pk=research.pk)
    assert research.files_count == 1
    assert research.files_size == 10


def test_without_files(research, research_file):
    assert not Research.objects.without_files().exists()
    research_file.archive()
    assert list(Research.objects.without_files()) == [research]


def test_in_category(research, other_category):
    assert list(Research.objects.in_category(research.category)) == [research]
    assert not Research.objects.in_category(other_category).exists()


def test_owned_by(research, other_research, user, other_user):
    assert list(Research.objects.owned_by(user)) == [research]
    assert list(Research.objects.owned_by(other_user)) == [other_research]
    assert not Research.objects.owned_by(AnonymousUser()).exists()


@pytest.mark.parametrize("who, expected", [
    ("user", {"Рост бактерий"}),
    ("other_user", {"Миграция птиц"}),
    ("moderator", {"Рост бактерий", "Миграция птиц"}),
])
def test_editable_by(request, research, other_research, who, expected):
    person = request.getfixturevalue(who)
    titles = set(
        Research.objects.editable_by(person).values_list("title", flat=True)
    )
    assert titles == expected


def test_with_related_avoids_extra_queries(
    research, django_assert_num_queries
):
    with django_assert_num_queries(1):
        research = Research.objects.with_related().get(pk=research.pk)
        assert research.category.name and research.author.name


def test_stats_ignore_deleted_files(research):
    ResearchFile.objects.create(
        research=research, name="old.txt", size_kb=10,
        status=ResearchFile.Status.DELETED,
    )
    research = Research.objects.with_file_stats().get(pk=research.pk)
    assert research.files_count == 0
    assert research.files_size == 0
