import pytest

from models import Author, Category
from models.authors import add_author, find_author


def test_add_author():
    authors = []
    add_author(authors, "Анна Смирнова", "anna@example.com", "НИИ")
    assert isinstance(authors[0], Author)
    assert authors[0].id == 1


def test_invalid_email_rejected():
    with pytest.raises(ValueError):
        add_author([], "Без почты", "no-email")


def test_find_author_by_email():
    authors = []
    add_author(authors, "Анна Смирнова", "anna@example.com")
    add_author(authors, "Иван Петров", "ivan@example.com")
    assert [a.name for a in find_author(authors, "IVAN@")] == ["Иван Петров"]


def test_from_data():
    author = Author.from_data({"id": 3, "name": "Олег", "email": "o@e.com"})
    category = Category.from_data({"id": 1, "name": "Химия"})
    assert str(author) == "Олег <o@e.com>"
    assert str(category) == "Химия"
