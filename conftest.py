"""Общие фикстуры Django-тестов."""
from datetime import date

import pytest

from authors.models import Author
from categories.models import Category
from files.models import ResearchFile
from researches.models import Research
from users.models import User

PASSWORD = "Sl0zhnyi-parol"


@pytest.fixture
def category(db):
    return Category.objects.create(name="Биология")


@pytest.fixture
def user(db):
    """Владелец: учётная запись, связанная с автором author."""
    return User.objects.create_user(
        "anna", "anna@ex.com", PASSWORD, name="Анна Смирнова",
    )


@pytest.fixture
def author(user):
    return Author.objects.create(
        name="Анна Смирнова", email="anna@ex.com", user=user,
    )


@pytest.fixture
def other_user(db):
    """Другой пользователь со своим профилем автора."""
    other = User.objects.create_user(
        "boris", "boris@ex.com", PASSWORD, name="Борис Орлов",
    )
    Author.objects.create(name="Борис Орлов", email="boris@ex.com",
                          user=other)
    return other


@pytest.fixture
def owner_client(client, author):
    client.force_login(author.user)
    return client


@pytest.fixture
def other_client(client, other_user):
    client.force_login(other_user)
    return client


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


@pytest.fixture(autouse=True)
def fast_password_hasher(settings):
    """Быстрое хеширование паролей: тесты не проверяют стойкость хеша."""
    settings.PASSWORD_HASHERS = [
        "django.contrib.auth.hashers.MD5PasswordHasher",
    ]
