"""Регистрация, вход/выход, профиль, смена и восстановление пароля."""
import re

import pytest
from django.contrib.auth import get_user
from django.core import mail
from django.urls import reverse

from authors.models import Author
from conftest import PASSWORD
from users.models import User


@pytest.mark.parametrize("name, url", [
    ("users:login", "/users/login/"),
    ("users:logout", "/users/logout/"),
    ("users:register", "/users/register/"),
    ("users:register_done", "/users/register/done/"),
    ("users:profile", "/users/profile/"),
    ("users:password_change", "/users/password-change/"),
    ("users:password_reset", "/users/password-reset/"),
])
def test_routes(name, url):
    assert reverse(name) == url


# ---------- регистрация ----------

def test_register(client, db):
    response = client.post(reverse("users:register"), {
        "username": "vera",
        "name": "Вера Ким",
        "email": "vera@ex.com",
        "organization": "",
        "password1": PASSWORD,
        "password2": PASSWORD,
    })
    assert response.status_code == 302
    assert response.url == reverse("users:register_done")
    assert User.objects.filter(username="vera").exists()
    assert client.get(response.url).status_code == 200


def test_register_with_errors(client, user):
    response = client.post(reverse("users:register"), {
        "username": "anna", "password1": "1", "password2": "2",
    })
    assert response.status_code == 200
    assert response.context["form"].errors
    assert User.objects.count() == 1


# ---------- вход и выход ----------

def test_login(client, user):
    response = client.post(
        reverse("users:login"), {"username": "anna", "password": PASSWORD}
    )
    assert response.status_code == 302
    assert response.url == reverse("homepage:index")
    assert get_user(client) == user


def test_login_wrong_password(client, user):
    response = client.post(
        reverse("users:login"), {"username": "anna", "password": "нет"}
    )
    assert response.status_code == 200
    assert not get_user(client).is_authenticated
    assert "Неверное имя пользователя или пароль." in \
        response.content.decode()


def test_login_redirects_to_next(client, user):
    response = client.post(
        reverse("users:login") + "?next=/researches/mine/",
        {"username": "anna", "password": PASSWORD,
         "next": "/researches/mine/"},
    )
    assert response.url == "/researches/mine/"


def test_logout_only_post(owner_client, user):
    assert owner_client.get(reverse("users:logout")).status_code == 405
    assert get_user(owner_client) == user
    response = owner_client.post(reverse("users:logout"))
    assert response.status_code == 302
    assert not get_user(owner_client).is_authenticated


def test_navigation(client, owner_client, moderator_client, user):
    guest = client.get("/").content.decode()
    assert "Регистрация" in guest and "Выйти" not in guest
    owner = owner_client.get("/").content.decode()
    assert "Мои исследования" in owner and "Анна Смирнова" in owner
    assert "Модератор" not in owner
    assert "Модератор" in moderator_client.get("/").content.decode()


# ---------- профиль ----------

def test_profile_requires_login(client, db):
    response = client.get(reverse("users:profile"))
    assert response.status_code == 302
    assert response.url.startswith(reverse("users:login"))


def test_profile_shows_current_user(owner_client, user):
    response = owner_client.get(reverse("users:profile"))
    assert response.context["object"] == user


def test_profile_update(owner_client, user):
    response = owner_client.post(reverse("users:profile"), {
        "name": "Анна Смирнова-Ли",
        "email": "anna.li@ex.com",
        "organization": "РТУ МИРЭА",
        "username": "hacker",
    })
    assert response.status_code == 302
    user = User.objects.get(pk=user.pk)
    assert user.username == "anna"
    assert user.name == "Анна Смирнова-Ли"
    assert user.email == "anna.li@ex.com"
    assert user.author.name == "Анна Смирнова-Ли"
    assert user.author.organization == "РТУ МИРЭА"


def test_profile_changes_only_own_data(owner_client, other_user):
    owner_client.post(reverse("users:profile"), {
        "name": "Новое имя", "email": "anna@ex.com", "organization": "",
    })
    other_user.refresh_from_db()
    assert other_user.name == "Борис Орлов"


def test_profile_creates_author_for_admin(admin_client):
    admin_client.post(reverse("users:profile"), {
        "name": "Администратор", "email": "admin@ex.com", "organization": "",
    })
    assert Author.objects.get(user__username="admin").name == "Администратор"


# ---------- пароли ----------

def test_password_change(owner_client, user):
    response = owner_client.post(reverse("users:password_change"), {
        "old_password": PASSWORD,
        "new_password1": "Novyi-parol-42",
        "new_password2": "Novyi-parol-42",
    })
    assert response.url == reverse("users:password_change_done")
    user.refresh_from_db()
    assert user.check_password("Novyi-parol-42")
    assert get_user(owner_client) == user  # сессия не прервалась


def test_password_change_wrong_old(owner_client, user):
    response = owner_client.post(reverse("users:password_change"), {
        "old_password": "неверный",
        "new_password1": "Novyi-parol-42",
        "new_password2": "Novyi-parol-42",
    })
    assert "old_password" in response.context["form"].errors
    user.refresh_from_db()
    assert user.check_password(PASSWORD)


def test_password_reset_full_cycle(client, user):
    response = client.post(
        reverse("users:password_reset"), {"email": "anna@ex.com"}
    )
    assert response.url == reverse("users:password_reset_done")
    assert len(mail.outbox) == 1
    letter = mail.outbox[0]
    assert letter.to == ["anna@ex.com"]
    assert letter.from_email == "storage@example.com"
    path = re.search(r"https?://[^/\s]+(/users/reset/\S+/)", letter.body)[1]

    response = client.get(path, follow=True)
    assert response.context["validlink"]
    set_password_url = response.redirect_chain[-1][0]
    response = client.post(set_password_url, {
        "new_password1": "Novyi-parol-42",
        "new_password2": "Novyi-parol-42",
    })
    assert response.url == reverse("users:password_reset_complete")
    user.refresh_from_db()
    assert user.check_password("Novyi-parol-42")

    # Ссылка одноразовая: после смены пароля токен недействителен.
    response = client.get(path, follow=True)
    assert not response.context["validlink"]


def test_password_reset_unknown_email(client, db):
    response = client.post(
        reverse("users:password_reset"), {"email": "nobody@ex.com"}
    )
    # Тот же ответ, что и для существующего адреса: наличие учётной записи
    # не раскрывается.
    assert response.url == reverse("users:password_reset_done")
    assert mail.outbox == []
