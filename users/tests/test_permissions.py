"""Группы и разрешения: модераторы, собственное разрешение, контекстный
процессор."""
from django.contrib.auth.models import Group, Permission
from django.test import RequestFactory

from conftest import MODERATORS
from users.context_processors import navigation_context
from users.models import User


def test_moderators_group_created_by_migration(db):
    codenames = set(
        Group.objects.get(name=MODERATORS)
        .permissions.values_list("codename", flat=True)
    )
    assert codenames == {
        "view_research", "change_research", "moderate_research",
        "view_researchfile", "change_researchfile",
    }


def test_custom_permission_exists(db):
    permission = Permission.objects.get(codename="moderate_research")
    assert permission.content_type.app_label == "researches"
    assert permission.name == "Может изменять любые исследования и их файлы"


def test_group_membership_gives_permission(user):
    assert not user.has_perm("researches.moderate_research")
    user.groups.add(Group.objects.get(name=MODERATORS))
    user = User.objects.get(pk=user.pk)  # кеш прав сбрасывается
    assert user.has_perm("researches.moderate_research")
    user.groups.clear()
    user = User.objects.get(pk=user.pk)
    assert not user.has_perm("researches.moderate_research")


def test_individual_permission_add_and_remove(other_user):
    permission = Permission.objects.get(codename="moderate_research")
    other_user.user_permissions.add(permission)
    user = User.objects.get(pk=other_user.pk)
    assert user.has_perm("researches.moderate_research")
    user.user_permissions.remove(permission)
    user = User.objects.get(pk=other_user.pk)
    assert not user.has_perm("researches.moderate_research")


def test_navigation_context(user, moderator):
    from django.contrib.auth.models import AnonymousUser

    request = RequestFactory().get("/")
    for person, is_moderator, author in (
        (AnonymousUser(), False, None),
        (user, False, user.author),
        (moderator, True, moderator.author),
    ):
        request.user = person
        context = navigation_context(request)
        assert context["is_moderator"] is is_moderator
        assert context["current_author"] == author
