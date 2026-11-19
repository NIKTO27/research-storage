"""Класс Category — область науки, к которой относится исследование."""
from typing import List, Optional


class Category:
    """Категория исследований."""

    def __init__(
        self, category_id: int, name: str, description: str = ""
    ) -> None:
        self.id = category_id
        self.name = name
        self.description = description

    @classmethod
    def from_data(cls, data: dict) -> "Category":
        """Создать категорию из словаря (данные JSON)."""
        return cls(data["id"], data["name"], data.get("description", ""))

    def to_data(self) -> dict:
        return {
            "id": self.id,
            "name": self.name,
            "description": self.description,
        }

    def __str__(self) -> str:
        return self.name


def find_category_by_id(
    categories: List[Category], category_id: int
) -> Optional[Category]:
    """Найти категорию по идентификатору."""
    return next((c for c in categories if c.id == category_id), None)


def find_category_by_name(
    categories: List[Category], name: str
) -> Optional[Category]:
    """Найти категорию по названию без учёта регистра."""
    name = name.strip().lower()
    return next((c for c in categories if c.name.lower() == name), None)
