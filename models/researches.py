"""Класс Research и функции работы с коллекцией исследований."""
from datetime import date
from typing import Iterator, List, Optional

from .authors import Author
from .categories import Category


class Research:
    """Научное исследование, к которому прикладываются файлы."""

    def __init__(
        self,
        research_id: int,
        title: str,
        category: Category,
        author: Author,
        research_date: str,
        description: str = "",
    ) -> None:
        """research_date — дата в формате ГГГГ-ММ-ДД."""
        if not title.strip():
            raise ValueError("Название исследования не может быть пустым")
        self.id = research_id
        self.title = title.strip()
        self.category = category
        self.author = author
        self.research_date = research_date
        self.description = description

    @property
    def date_value(self) -> date:
        """Дата исследования как объект date."""
        return date.fromisoformat(self.research_date)

    def age_days(self, today: Optional[date] = None) -> int:
        """Сколько дней прошло с даты исследования."""
        return ((today or date.today()) - self.date_value).days

    def matches(self, query: str) -> bool:
        """Содержит ли название или описание строку запроса."""
        query = query.lower().strip()
        return query in self.title.lower() or query in self.description.lower()

    def to_data(self) -> dict:
        return {
            "id": self.id,
            "title": self.title,
            "category_id": self.category.id,
            "author_id": self.author.id,
            "research_date": self.research_date,
            "description": self.description,
        }

    def __str__(self) -> str:
        return (
            f"{self.title} [{self.category}] — {self.author.name}, "
            f"{self.date_value:%d.%m.%Y}"
        )


def add_research(
    researches: List[Research],
    title: str,
    category: Category,
    author: Author,
    research_date: date,
    description: str = "",
) -> Research:
    """Создать объект Research и добавить его в коллекцию."""
    if research_date > date.today():
        raise ValueError("Дата исследования не может быть в будущем")
    new_id = max((r.id for r in researches), default=0) + 1
    research = Research(
        new_id, title, category, author, research_date.isoformat(),
        description,
    )
    researches.append(research)
    return research


def find_research(researches: List[Research], query: str) -> List[Research]:
    """Найти исследования по подстроке в названии или описании."""
    return [r for r in researches if r.matches(query)]


def find_research_by_id(
    researches: List[Research], research_id: int
) -> Optional[Research]:
    """Найти исследование по идентификатору."""
    return next((r for r in researches if r.id == research_id), None)


def filter_researches_by_category(
    researches: List[Research], category: Category
) -> Iterator[Research]:
    """Генератор исследований выбранной категории."""
    return (r for r in researches if r.category is category)


def filter_researches_by_author(
    researches: List[Research], author: Author
) -> List[Research]:
    """Исследования выбранного автора."""
    return [r for r in researches if r.author is author]


def filter_researches_by_period(
    researches: List[Research], date_from: date, date_to: date
) -> List[Research]:
    """Исследования, проведённые в интервале дат (включительно)."""
    return [r for r in researches if date_from <= r.date_value <= date_to]


def sort_researches(researches: List[Research]) -> List[Research]:
    """Сначала новые исследования, затем по названию."""
    return sorted(
        researches, key=lambda r: (r.research_date, r.title), reverse=True
    )
