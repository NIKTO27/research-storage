"""Методы FileQuerySet: фильтрация по статусу, формату, занятость имени."""
import pytest

from files.models import ResearchFile

Status = ResearchFile.Status


def test_three_statuses(files_by_status):
    assert list(ResearchFile.objects.active()) == [files_by_status["active"]]
    assert list(ResearchFile.objects.archived()) == \
        [files_by_status["archived"]]
    assert list(ResearchFile.objects.deleted()) == \
        [files_by_status["deleted"]]


@pytest.mark.parametrize("method, expected", [
    ("active", {Status.ACTIVE}),
    ("archived", {Status.ARCHIVED}),
    ("deleted", {Status.DELETED}),
    ("stored", {Status.ACTIVE, Status.ARCHIVED}),
])
def test_filter_by_status(files_by_status, method, expected):
    queryset = getattr(ResearchFile.objects, method)()
    assert set(queryset.values_list("status", flat=True)) == expected


def test_of_type_ignores_case(research_file):
    assert list(ResearchFile.objects.of_type("CSV")) == [research_file]
    assert not ResearchFile.objects.of_type("pdf").exists()


def test_with_related_one_query(research_file, django_assert_num_queries):
    with django_assert_num_queries(1):
        file = ResearchFile.objects.with_related().get(pk=research_file.pk)
        assert file.research.author.name and file.research.category.name


def test_name_taken_case_insensitive_cyrillic(research):
    ResearchFile.objects.create(research=research, name="Отчёт.pdf",
                                size_kb=5)
    assert ResearchFile.objects.name_taken(research, "ОТЧЁТ.PDF")


def test_name_taken_only_inside_research(research_file, other_research):
    assert not ResearchFile.objects.name_taken(
        other_research, "measurements.csv"
    )


@pytest.mark.parametrize("status, taken", [
    (Status.ACTIVE, True),
    (Status.ARCHIVED, True),
    (Status.DELETED, False),
])
def test_name_taken_by_status(research_file, status, taken):
    # Удалённый файл не занимает имя — как отменённая бронь не занимает
    # помещение.
    research_file.status = status
    research_file.save()
    assert ResearchFile.objects.name_taken(
        research_file.research, "measurements.csv"
    ) is taken


def test_name_taken_excludes_itself(research_file):
    assert not ResearchFile.objects.name_taken(
        research_file.research, research_file.name,
        exclude_pk=research_file.pk,
    )
