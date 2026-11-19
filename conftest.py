"""Общие фикстуры Django-тестов."""
from datetime import date

import pytest

from authors.models import Author
from categories.models import Category
from files.models import ResearchFile
from researches.models import Research


@pytest.fixture
def category(db):
    return Category.objects.create(name="Биология")


@pytest.fixture
def author(db):
    return Author.objects.create(name="Анна Смирнова", email="anna@ex.com")


@pytest.fixture
def research(category, author):
    return Research.objects.create(
        title="Рост бактерий",
        description="Влияние температуры",
        category=category,
        author=author,
        research_date=date(2026, 3, 15),
    )


@pytest.fixture
def research_file(research):
    return ResearchFile.objects.create(
        research=research, name="Measurements.CSV", size_kb=2048,
    )
