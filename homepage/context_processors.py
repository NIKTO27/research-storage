"""Контекстный процессор: общие данные для всех шаблонов."""
from django.db.models import Sum

from files.models import ResearchFile


def storage_info(request):
    """Название сервиса и заполненность хранилища (для подвала)."""
    total = ResearchFile.objects.active().aggregate(
        total=Sum("size_kb", default=0)
    )["total"]
    return {
        "site_name": "Хранилище результатов исследований",
        "storage_used_bytes": total * 1024,
        "storage_files_count": ResearchFile.objects.active().count(),
    }
