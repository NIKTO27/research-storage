"""Класс Author и функции работы с авторами исследований."""
from typing import List, Optional


class Author:
    """Автор исследования."""

    def __init__(
        self,
        author_id: int,
        name: str,
        email: str,
        organization: str = "",
    ) -> None:
        self.id = author_id
        self.name = name
        self.email = email
        self.organization = organization

    @staticmethod
    def validate_email(email: str) -> bool:
        """Простейшая проверка адреса электронной почты."""
        return "@" in email and "." in email.split("@")[-1]

    @classmethod
    def from_data(cls, data: dict) -> "Author":
        """Создать автора из словаря (данные JSON)."""
        return cls(
            data["id"], data["name"], data["email"],
            data.get("organization", ""),
        )

    def to_data(self) -> dict:
        return {
            "id": self.id,
            "name": self.name,
            "email": self.email,
            "organization": self.organization,
        }

    def __str__(self) -> str:
        return f"{self.name} <{self.email}>"


def add_author(
    authors: List[Author], name: str, email: str, organization: str = ""
) -> None:
    """Создать объект Author и добавить его в коллекцию."""
    if not Author.validate_email(email):
        raise ValueError("Некорректный адрес электронной почты")
    new_id = max((a.id for a in authors), default=0) + 1
    authors.append(Author(new_id, name, email, organization))


def find_author(authors: List[Author], query: str) -> List[Author]:
    """Найти авторов по имени или e-mail."""
    query = query.lower().strip()
    return [
        a for a in authors
        if query in a.name.lower() or query in a.email.lower()
    ]


def find_author_by_id(
    authors: List[Author], author_id: int
) -> Optional[Author]:
    """Найти автора по идентификатору."""
    return next((a for a in authors if a.id == author_id), None)


def show_authors(authors: List[Author]) -> None:
    """Вывести список авторов."""
    if not authors:
        print("Авторы не найдены")
    for author in authors:
        print(f"{author.id:>3}. {author} — {author.organization}")
