from datetime import date

import pytest

from researches import (
    add_research,
    filter_researches_by_category,
    filter_researches_by_period,
    find_research,
    sort_researches,
)


def make_researches():
    researches = {}
    add_research(researches, "Рост бактерий", "Биология", "Анна",
                 date(2026, 3, 15), "температура и рост")
    add_research(researches, "Нейросеть для текстов", "Информатика", "Иван",
                 date(2025, 11, 2))
    return researches


def test_add_research():
    assert len(make_researches()) == 2


def test_future_date_rejected():
    with pytest.raises(ValueError):
        add_research({}, "Будущее", "Физика", "Олег", date(2999, 1, 1))


def test_find_research_by_description():
    assert find_research(make_researches(), "ТЕМПЕРАТУРА")


def test_filter_by_category():
    found = list(filter_researches_by_category(make_researches(), "биология"))
    assert [r["title"] for r in found] == ["Рост бактерий"]


def test_filter_by_period():
    found = filter_researches_by_period(
        make_researches(), date(2025, 1, 1), date(2025, 12, 31)
    )
    assert len(found) == 1


def test_sort_newest_first():
    assert sort_researches(make_researches())[0]["title"] == "Рост бактерий"
