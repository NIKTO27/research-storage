"""Функции для работы с исследованиями."""
from datetime import date
from typing import Iterator


def add_research(
    researches: dict[int, dict],
    title: str,
    category: str,
    author: str,
    research_date: date,
    description: str = "",
) -> dict:
    """Создать исследование с новым идентификатором и добавить в словарь."""
    if not title.strip():
        raise ValueError("Название исследования не может быть пустым")
    if research_date > date.today():
        raise ValueError("Дата исследования не может быть в будущем")
    research_id = max(researches, default=0) + 1
    research = {
        "id": research_id,
        "title": title.strip(),
        "category": category,
        "author": author,
        "research_date": research_date.isoformat(),
        "description": description,
    }
    researches[research_id] = research
    return research


def find_research(researches: dict[int, dict], query: str) -> list[dict]:
    """Найти исследования по подстроке в названии или описании."""
    query = query.lower().strip()
    return [
        research for research in researches.values()
        if query in research["title"].lower()
        or query in research["description"].lower()
    ]


def filter_researches_by_category(
    researches: dict[int, dict],
    category: str,
) -> Iterator[dict]:
    """Генератор исследований выбранной категории."""
    category = category.lower()
    return (
        research for research in researches.values()
        if research["category"].lower() == category
    )


def filter_researches_by_period(
    researches: dict[int, dict],
    date_from: date,
    date_to: date,
) -> list[dict]:
    """Исследования, проведённые в интервале дат (включительно)."""
    return [
        research for research in researches.values()
        if date_from.isoformat() <= research["research_date"]
        <= date_to.isoformat()
    ]


def sort_researches(researches: dict[int, dict]) -> list[dict]:
    """Отсортировать: сначала новые исследования, затем по названию."""
    return sorted(
        researches.values(),
        key=lambda research: (research["research_date"], research["title"]),
        reverse=True,
    )


def get_categories(researches: dict[int, dict]) -> set[str]:
    """Множество категорий, встречающихся в исследованиях."""
    return {research["category"] for research in researches.values()}
