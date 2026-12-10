"""Переменные навигации, доступные во всех шаблонах (ПР14)."""
from researches.models import can_manage_all


def navigation_context(request):
    user = request.user
    return {
        # Бейдж «Модератор» и права на чужие исследования.
        "is_moderator": can_manage_all(user),
        # Профиль автора текущего пользователя (None — у гостя/без профиля).
        "current_author": getattr(user, "author_profile", None),
    }
