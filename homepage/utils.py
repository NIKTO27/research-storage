"""Общие вспомогательные функции веб-части проекта."""
from datetime import date

from django.db.models import Q
from django.db.models.functions import Lower


def text_search(queryset, query, *fields):
    """Регистронезависимый поиск подстроки по нескольким полям."""
    query = (query or "").strip().lower()
    if not query:
        return queryset
    condition = Q()
    annotations = {}
    for field in fields:
        alias = field.replace("__", "_") + "_lower"
        annotations[alias] = Lower(field)
        condition |= Q(**{f"{alias}__contains": query})
    return queryset.annotate(**annotations).filter(condition)


def parse_date(value):
    """Строка ГГГГ-ММ-ДД -> date; при ошибке None."""
    try:
        return date.fromisoformat(value) if value else None
    except ValueError:
        return None


def parse_int(value):
    """Строка -> int; при ошибке None."""
    try:
        return int(value)
    except (TypeError, ValueError):
        return None
