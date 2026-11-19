from datetime import date

import pytest

from models import Author, Category, Research
from models.researches import (
    add_research,
    filter_researches_by_category,
    filter_researches_by_period,
    find_research,
    sort_researches,
)

BIO = Category(1, "Биология")
IT = Category(2, "Информатика")
ANNA = Author(1, "Анна", "anna@example.com")


def make_researches():
    researches = []
    add_research(researches, "Рост бактерий", BIO, ANNA,
                 date(2026, 3, 15), "температура и рост")
    add_research(researches, "Нейросеть для текстов", IT, ANNA,
                 date(2025, 11, 2))
    return researches


def test_add_research_creates_objects_with_links():
    research = make_researches()[0]
    assert isinstance(research, Research)
    assert research.category.name == "Биология"
    assert research.author.email == "anna@example.com"


def test_future_date_rejected():
    with pytest.raises(ValueError):
        add_research([], "Будущее", BIO, ANNA, date(2999, 1, 1))


def test_empty_title_rejected():
    with pytest.raises(ValueError):
        Research(1, "   ", BIO, ANNA, "2025-01-01")


def test_find_research_by_description():
    assert find_research(make_researches(), "ТЕМПЕРАТУРА")


def test_filter_by_category():
    found = list(filter_researches_by_category(make_researches(), BIO))
    assert [r.title for r in found] == ["Рост бактерий"]


def test_filter_by_period():
    found = filter_researches_by_period(
        make_researches(), date(2025, 1, 1), date(2025, 12, 31)
    )
    assert len(found) == 1


def test_sort_newest_first():
    assert sort_researches(make_researches())[0].title == "Рост бактерий"
