"""Формы пользователей: регистрация, вход, профиль."""
import pytest

from authors.models import Author
from conftest import PASSWORD
from users.forms import CustomUserCreationForm, LoginForm, UserProfileForm


def registration_data(**changes):
    data = {
        "username": "vera",
        "name": "Вера Ким",
        "email": "vera@ex.com",
        "organization": "МИРЭА",
        "password1": PASSWORD,
        "password2": PASSWORD,
    }
    data.update(changes)
    return data


def test_registration_valid_creates_user_and_author(db):
    form = CustomUserCreationForm(registration_data())
    assert form.is_valid(), form.errors
    user = form.save()
    assert user.check_password(PASSWORD)
    assert user.author.name == "Вера Ким"
    assert user.author.email == "vera@ex.com"
    assert user.author.organization == "МИРЭА"


@pytest.mark.parametrize("changes, field", [
    ({"username": "anna"}, "username"),
    ({"password2": "другой-пароль-1"}, "password2"),
    ({"password1": "12345", "password2": "12345"}, "password2"),
    ({"email": "не-почта"}, "email"),
    ({"email": "ANNA@ex.com"}, "email"),
    ({"name": " "}, "name"),
    ({"username": ""}, "username"),
])
def test_registration_invalid(user, changes, field):
    form = CustomUserCreationForm(registration_data(**changes))
    assert not form.is_valid()
    assert field in form.errors


def test_registration_rejects_email_of_author_without_account(db):
    Author.objects.create(name="Старый автор", email="old@ex.com")
    form = CustomUserCreationForm(registration_data(email="old@ex.com"))
    assert not form.is_valid()
    assert "администратору" in form.errors["email"][0]


def test_login_form(user):
    assert LoginForm(data={"username": "anna", "password": PASSWORD}) \
        .is_valid()
    form = LoginForm(data={"username": "anna", "password": "нет"})
    assert not form.is_valid()
    assert form.non_field_errors() == [
        "Неверное имя пользователя или пароль."
    ]


def test_profile_form_has_no_username(user):
    form = UserProfileForm(instance=user)
    assert set(form.fields) == {"name", "email", "organization"}


def test_profile_form_keeps_own_email(user):
    form = UserProfileForm(
        {"name": "Анна", "email": "anna@ex.com", "organization": ""},
        instance=user,
    )
    assert form.is_valid(), form.errors


def test_profile_form_rejects_foreign_email(user, other_user):
    form = UserProfileForm(
        {"name": "Анна", "email": "boris@ex.com", "organization": ""},
        instance=user,
    )
    assert not form.is_valid()
    assert "email" in form.errors
