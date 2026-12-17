"""Пользовательская модель: создание, хеширование пароля, связь с автором."""
from django.contrib.auth import get_user_model

from authors.models import Author
from conftest import PASSWORD
from users.models import User


def test_auth_user_model_is_custom():
    assert get_user_model() is User
    assert User._meta.db_table == "auth_user"


def test_create_user_hashes_password(db):
    user = User.objects.create_user(
        "vera", "vera@ex.com", PASSWORD, name="Вера Ким",
    )
    saved = User.objects.get(username="vera")
    assert saved.password != PASSWORD
    assert saved.password.startswith("md5$")  # алгоритм тестовых настроек
    assert saved.check_password(PASSWORD)
    assert not saved.check_password("неверный")
    assert saved.is_active and not saved.is_staff and not saved.is_superuser
    assert user.name == "Вера Ким"


def test_set_password_rehashes(user):
    old_hash = user.password
    user.set_password("Novyi-parol-42")
    user.save()
    user.refresh_from_db()
    assert user.password != old_hash
    assert user.check_password("Novyi-parol-42")


def test_create_superuser(db):
    admin = User.objects.create_superuser("root", "root@ex.com", PASSWORD)
    assert admin.is_staff and admin.is_superuser


def test_str_uses_name_or_username(db):
    assert str(User(username="vera", name="Вера Ким")) == "Вера Ким"
    assert str(User(username="vera")) == "vera"


def test_author_link(user):
    assert user.author_profile == Author.objects.get(user=user)
    assert user.author.user == user


def test_author_profile_none_without_author(db):
    user = User.objects.create_user("noauthor", "na@ex.com", PASSWORD)
    assert user.author_profile is None


def test_author_kept_when_user_deleted(user):
    author_pk = user.author.pk
    user.delete()
    assert Author.objects.get(pk=author_pk).user is None
