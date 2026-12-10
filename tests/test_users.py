"""ПР14: пользователи, регистрация, профиль, пароли, разграничение доступа."""
import re

import pytest
from django.contrib.auth import get_user_model
from django.contrib.auth.models import Group, Permission
from django.core import mail
from django.urls import reverse

from authors.models import Author
from conftest import PASSWORD
from files.models import ResearchFile
from researches.models import Research
from users.models import User

MODERATORS = "Модераторы исследований"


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


# ---------- модель пользователя ----------

def test_auth_user_model_is_custom():
    assert get_user_model() is User
    assert User._meta.db_table == "auth_user"


def test_moderators_group_created_by_migration(db):
    codenames = set(
        Group.objects.get(name=MODERATORS)
        .permissions.values_list("codename", flat=True)
    )
    assert {"moderate_research", "change_research"} <= codenames


# ---------- регистрация, вход, выход ----------

def test_register_creates_user_and_author(client, db):
    response = client.post(reverse("users:register"), registration_data())
    assert response.status_code == 302
    assert response.url == reverse("users:register_done")
    user = User.objects.get(username="vera")
    assert user.check_password(PASSWORD)
    assert user.author.name == "Вера Ким"
    assert user.author.organization == "МИРЭА"


@pytest.mark.parametrize("changes, field", [
    ({"username": "anna"}, "username"),
    ({"password2": "другой-пароль-1"}, "password2"),
    ({"email": "anna@ex.com"}, "email"),
    ({"email": "не-почта"}, "email"),
    ({"password1": "12345", "password2": "12345"}, "password2"),
])
def test_register_validation(client, author, changes, field):
    response = client.post(
        reverse("users:register"), registration_data(**changes)
    )
    assert response.status_code == 200
    assert field in response.context["form"].errors


def test_register_rejects_email_of_author_without_account(client, db):
    Author.objects.create(name="Старый автор", email="old@ex.com")
    response = client.post(
        reverse("users:register"), registration_data(email="OLD@ex.com")
    )
    assert "администратору" in str(response.context["form"].errors)


def test_login_and_logout(client, user):
    response = client.post(
        reverse("users:login"), {"username": "anna", "password": PASSWORD}
    )
    assert response.status_code == 302
    assert client.get("/").context["user"].is_authenticated
    assert client.get(reverse("users:logout")).status_code == 405
    client.post(reverse("users:logout"))
    assert not client.get("/").context["user"].is_authenticated


def test_login_wrong_password(client, user):
    response = client.post(
        reverse("users:login"), {"username": "anna", "password": "нет"}
    )
    assert "Неверное имя пользователя или пароль." in \
        response.content.decode()


def test_navigation_depends_on_auth(client, owner_client):
    html = owner_client.get("/").content.decode()
    assert "Мои исследования" in html and "Выйти" in html
    owner_client.logout()
    html = owner_client.get("/").content.decode()
    assert "Регистрация" in html and "Выйти" not in html


# ---------- профиль ----------

def test_profile_requires_login(client, db):
    response = client.get(reverse("users:profile"))
    assert response.status_code == 302
    assert response.url.startswith(reverse("users:login"))


def test_profile_update_syncs_author(owner_client, user):
    response = owner_client.post(reverse("users:profile"), {
        "name": "Анна Смирнова-Ли",
        "email": "anna.li@ex.com",
        "organization": "РТУ МИРЭА",
        "username": "hacker",
    })
    assert response.status_code == 302
    user.refresh_from_db()
    assert user.username == "anna"
    assert user.author.name == "Анна Смирнова-Ли"
    assert user.author.email == "anna.li@ex.com"
    assert user.author.organization == "РТУ МИРЭА"


def test_profile_creates_author_for_user_without_one(client, db):
    admin = User.objects.create_superuser("root", "root@ex.com", PASSWORD)
    client.force_login(admin)
    response = client.get(reverse("researches:create"))
    assert response.url == reverse("users:profile")
    client.post(reverse("users:profile"), {
        "name": "Администратор", "email": "root@ex.com", "organization": "",
    })
    assert Author.objects.get(user=admin).name == "Администратор"


# ---------- пароли и почта ----------

def test_password_change(owner_client, user):
    response = owner_client.post(reverse("users:password_change"), {
        "old_password": PASSWORD,
        "new_password1": "Novyi-parol-42",
        "new_password2": "Novyi-parol-42",
    })
    assert response.url == reverse("users:password_change_done")
    user.refresh_from_db()
    assert user.check_password("Novyi-parol-42")


def test_password_reset_email_and_link(client, user):
    response = client.post(
        reverse("users:password_reset"), {"email": "anna@ex.com"}
    )
    assert response.url == reverse("users:password_reset_done")
    assert len(mail.outbox) == 1
    letter = mail.outbox[0]
    assert letter.from_email == "storage@example.com"
    link = re.search(r"http://\S+/users/reset/\S+/", letter.body).group()
    path = link.split("testserver", 1)[1]
    response = client.get(path, follow=True)
    assert response.context["validlink"]
    response = client.post(response.redirect_chain[-1][0], {
        "new_password1": "Novyi-parol-42",
        "new_password2": "Novyi-parol-42",
    })
    assert response.url == reverse("users:password_reset_complete")
    user.refresh_from_db()
    assert user.check_password("Novyi-parol-42")


def test_password_reset_unknown_email_sends_nothing(client, db):
    response = client.post(
        reverse("users:password_reset"), {"email": "nobody@ex.com"}
    )
    assert response.url == reverse("users:password_reset_done")
    assert mail.outbox == []


# ---------- разграничение доступа ----------

def test_anonymous_cannot_create(client, db):
    response = client.get(reverse("researches:create"))
    assert response.status_code == 302
    assert response.url == (
        f"{reverse('users:login')}?next={reverse('researches:create')}"
    )


def test_owner_assigned_on_server(owner_client, other_user, category, author):
    owner_client.post(reverse("researches:create"), {
        "title": "Чужой автор не подставится",
        "category": category.pk,
        "author": other_user.author.pk,
        "research_date": "2026-01-10",
    })
    created = Research.objects.get(title="Чужой автор не подставится")
    assert created.author == author


def test_my_researches_only_own(other_client, research):
    response = other_client.get(reverse("researches:mine"))
    assert response.context["page_obj"].paginator.count == 0
    assert "author" not in response.context["form"].fields


def test_my_researches_requires_login(client, db):
    assert client.get(reverse("researches:mine")).status_code == 302


def test_foreign_research_edit_upload_404(other_client, research):
    for name in ("researches:update", "researches:upload"):
        url = reverse(name, args=[research.slug])
        assert other_client.get(url).status_code == 404


def test_foreign_file_status_404(other_client, research_file):
    url = reverse("files:status", args=[research_file.pk])
    assert other_client.post(url, {"status": "deleted"}).status_code == 404
    research_file.refresh_from_db()
    assert research_file.status == ResearchFile.Status.ACTIVE


def test_unknown_file_status_404(owner_client):
    url = reverse("files:status", args=[999999])
    assert owner_client.post(url, {"status": "deleted"}).status_code == 404


def test_edit_buttons_only_for_owner(client, other_client, research):
    url = research.get_absolute_url()
    assert "Редактировать" not in other_client.get(url).content.decode()
    client.force_login(research.author.user)
    assert "Редактировать" in client.get(url).content.decode()


def test_public_pages_open_for_anonymous(client, research_file):
    for url in ("/", "/researches/", research_file.research.get_absolute_url(),
                "/researches/statistics/", "/files/", "/authors/"):
        assert client.get(url).status_code == 200


# ---------- группы и разрешения ----------

def test_moderator_group_gives_access(other_client, other_user, research):
    url = reverse("researches:update", args=[research.slug])
    assert other_client.get(url).status_code == 404
    other_user.groups.add(Group.objects.get(name=MODERATORS))
    response = other_client.get(url)
    assert response.status_code == 200
    assert response.context["is_moderator"]
    assert "Модератор" in response.content.decode()


def test_individual_permission_add_and_remove(other_user):
    permission = Permission.objects.get(codename="moderate_research")
    other_user.user_permissions.add(permission)
    user = User.objects.get(pk=other_user.pk)  # сброс кеша прав
    assert user.has_perm("researches.moderate_research")
    user.user_permissions.remove(permission)
    user = User.objects.get(pk=other_user.pk)
    assert not user.has_perm("researches.moderate_research")
