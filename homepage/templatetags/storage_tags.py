"""Собственные фильтры шаблонов проекта."""
from django import template
from django.template.defaultfilters import filesizeformat

register = template.Library()


@register.filter
def kbsize(value):
    """Размер в килобайтах -> «2,0 МБ» (через встроенный filesizeformat)."""
    try:
        return filesizeformat(int(value) * 1024)
    except (TypeError, ValueError):
        return "—"
