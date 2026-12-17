"""Общие фикстуры тестов (ПР15).

Фикстуры видны во всех тестовых модулях проекта без импорта. Все записи
создаются в отдельной тестовой базе, которую pytest-django создаёт перед
запуском и удаляет после него; рабочая db.sqlite3 не меняется.
"""
from datetime import date

import pytest
from django.contrib.auth.models import Group
from django.test import Client

from authors.models import Author
from categories.models import Category
from files.models import ResearchFile
from researches.models import Research
from users.models import User

PASSWORD = "Sl0zhnyi-parol"
MODERATORS = "Модераторы исследований"


@pytest.fixture(autouse=True)
def fast_password_hasher(settings):
    """Быстрое хеширование паролей: тесты не проверяют стойкость хеша."""
    settings.PASSWORD_HASHERS = [
        "django.contrib.auth.hashers.MD5PasswordHasher",
    ]


@pytest.fixture
def media(settings, tmp_path):
    """Загруженные в тестах файлы попадают во временный каталог."""
    settings.MEDIA_ROOT = tmp_path
    return tmp_path


# ---------- справочники ----------

@pytest.fixture
def category(db):
    return Category.objects.create(name="Биология")


@pytest.fixture
def other_category(db):
    return Category.objects.create(name="Физика")


# ---------- пользователи ----------

def make_user(username, name, email):
    """Пользователь с профилем автора (как после регистрации)."""
    user = User.objects.create_user(username, email, PASSWORD, name=name)
    Author.objects.create(name=name, email=email, user=user)
    return user


@pytest.fixture
def user(db):
    """Первый пользователь — владелец исследования research."""
    return make_user("anna", "Анна Смирнова", "anna@ex.com")


@pytest.fixture
def author(user):
    return user.author


@pytest.fixture
def other_user(db):
    """Второй пользователь со своим профилем автора."""
    return make_user("boris", "Борис Орлов", "boris@ex.com")


@pytest.fixture
def moderator(db):
    """Пользователь из группы «Модераторы исследований»."""
    moderator = make_user("mod", "Мария Модератор", "mod@ex.com")
    moderator.groups.add(Group.objects.get(name=MODERATORS))
    return moderator


def logged_in(user):
    """Отдельный клиент (браузер) с выполненным входом."""
    client = Client()
    client.force_login(user)
    return client


@pytest.fixture
def owner_client(user):
    return logged_in(user)


@pytest.fixture
def other_client(other_user):
    return logged_in(other_user)


@pytest.fixture
def moderator_client(moderator):
    return logged_in(moderator)


@pytest.fixture
def admin_client(db):
    admin = User.objects.create_superuser("admin", "admin@ex.com", PASSWORD)
    return logged_in(admin)


# ---------- исследования и файлы ----------

@pytest.fixture
def research(category, author):
    """Исследование первого пользователя."""
    return Research.objects.create(
        title="Рост бактерий",
        description="Влияние температуры",
        category=category,
        author=author,
        research_date=date(2026, 3, 15),
    )


@pytest.fixture
def other_research(category, other_user):
    """Исследование второго пользователя."""
    return Research.objects.create(
        title="Миграция птиц",
        category=category,
        author=other_user.author,
        research_date=date(2026, 2, 1),
    )


@pytest.fixture
def research_file(research):
    return ResearchFile.objects.create(
        research=research, name="Measurements.CSV", size_kb=2048,
    )


@pytest.fixture
def other_file(other_research):
    """Файл в исследовании второго пользователя."""
    return ResearchFile.objects.create(
        research=other_research, name="birds.xlsx", size_kb=100,
    )


@pytest.fixture
def files_by_status(research):
    """По одному файлу в каждом статусе."""
    Status = ResearchFile.Status
    return {
        status: ResearchFile.objects.create(
            research=research, name=f"{status}.csv", size_kb=10,
            status=status,
        )
        for status in (Status.ACTIVE, Status.ARCHIVED, Status.DELETED)
    }


@pytest.fixture
def research_form_data(category):
    """Корректные данные формы исследования (POST)."""
    return {
        "title": "Новое исследование почвы",
        "description": "",
        "category": category.pk,
        "research_date": "2025-05-01",
    }
