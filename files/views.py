from django.shortcuts import get_object_or_404, render

from categories.models import Category
from homepage.utils import paginate, parse_int, text_search

from .models import LARGE_FILE_KB, MAX_FILE_SIZE_KB, ResearchFile

SORT_OPTIONS = {
    "new": ("-uploaded_at", "Сначала новые"),
    "name": ("name", "По имени"),
    "-size": ("-size_kb", "Сначала большие"),
    "size": ("size_kb", "Сначала маленькие"),
}


def extensions():
    return ResearchFile.objects.order_by("extension").values_list(
        "extension", flat=True
    ).distinct()


def file_list(request):
    """Файлы: поиск, фильтры, сортировка, пагинация."""
    files = ResearchFile.objects.select_related(
        "research", "research__author"
    )
    files = text_search(
        files, request.GET.get("q"), "name", "research__title"
    )
    extension = request.GET.get("ext", "")
    if extension:
        files = files.filter(extension=extension)
    status = request.GET.get("status", "active")
    if status == "active":
        files = files.filter(is_deleted=False)
    elif status == "deleted":
        files = files.filter(is_deleted=True)
    category_id = parse_int(request.GET.get("category"))
    if category_id:
        files = files.filter(research__category_id=category_id)
    if request.GET.get("large") == "1":
        files = files.filter(size_kb__gte=LARGE_FILE_KB)

    sort = request.GET.get("sort", "new")
    if sort not in SORT_OPTIONS:
        sort = "new"
    files = files.order_by(SORT_OPTIONS[sort][0], "name")

    context = {
        "page_obj": paginate(request, files, 8),
        "extensions": extensions(),
        "categories": Category.objects.only("id", "name"),
        "sort_options": {k: v[1] for k, v in SORT_OPTIONS.items()},
        "filters": request.GET,
        "status": status,
    }
    return render(request, "files/file_list.html", context)


def file_detail(request, file_id):
    file = get_object_or_404(
        ResearchFile.objects.select_related(
            "research__author", "research__category"
        ),
        pk=file_id,
    )
    return render(request, "files/file_detail.html", {"file": file})


def file_search(request):
    """Поиск действующих файлов по формату и диапазону размера."""
    extension = request.GET.get("ext", "")
    min_kb = parse_int(request.GET.get("min_kb")) or 0
    max_kb = parse_int(request.GET.get("max_kb")) or MAX_FILE_SIZE_KB
    files = ResearchFile.objects.none()
    if extension:
        files = ResearchFile.objects.select_related("research").filter(
            is_deleted=False,
            extension=extension,
            size_kb__range=(min_kb, max_kb),
        ).order_by("-size_kb")
    context = {
        "extensions": extensions(),
        "extension": extension,
        "min_kb": min_kb,
        "max_kb": max_kb,
        "files": files,
    }
    return render(request, "files/file_search.html", context)
