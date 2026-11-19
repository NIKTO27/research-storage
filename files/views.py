from django.contrib import messages
from django.shortcuts import get_object_or_404, redirect, render
from django.views.decorators.http import require_POST

from categories.models import Category
from homepage.utils import paginate, parse_int, text_search
from researches.models import Research

from .forms import FileStatusForm, FileUploadForm
from .models import MAX_FILE_SIZE_KB, ResearchFile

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
    files = ResearchFile.objects.with_related()
    files = text_search(
        files, request.GET.get("q"), "name", "research__title"
    )
    extension = request.GET.get("ext", "")
    if extension:
        files = files.of_type(extension)
    status = request.GET.get("status", ResearchFile.Status.ACTIVE)
    if status in ResearchFile.Status.values:
        files = files.filter(status=status)
    category_id = parse_int(request.GET.get("category"))
    if category_id:
        files = files.filter(research__category_id=category_id)
    if request.GET.get("large") == "1":
        files = files.filter(is_large=True)

    sort = request.GET.get("sort", "new")
    if sort not in SORT_OPTIONS:
        sort = "new"
    files = files.order_by(SORT_OPTIONS[sort][0], "name")

    context = {
        "page_obj": paginate(request, files, 8),
        "extensions": extensions(),
        "categories": Category.objects.only("id", "name"),
        "statuses": ResearchFile.Status.choices,
        "sort_options": {k: v[1] for k, v in SORT_OPTIONS.items()},
        "filters": request.GET,
        "status": status,
    }
    return render(request, "files/file_list.html", context)


def file_detail(request, file_id):
    file = get_object_or_404(ResearchFile.objects.with_related(), pk=file_id)
    return render(request, "files/file_detail.html", {"file": file})


def file_search(request):
    """Поиск доступных файлов по формату и диапазону размера."""
    extension = request.GET.get("ext", "")
    min_kb = parse_int(request.GET.get("min_kb")) or 0
    max_kb = parse_int(request.GET.get("max_kb")) or MAX_FILE_SIZE_KB
    files = ResearchFile.objects.none()
    if extension:
        files = ResearchFile.objects.with_related().active().of_type(
            extension
        ).filter(size_kb__range=(min_kb, max_kb)).order_by("-size_kb")
    context = {
        "extensions": extensions(),
        "extension": extension,
        "min_kb": min_kb,
        "max_kb": max_kb,
        "files": files,
    }
    return render(request, "files/file_search.html", context)


def file_upload(request, slug):
    """Загрузка файла результата к исследованию (multipart-форма)."""
    research = get_object_or_404(Research, slug=slug)
    form = FileUploadForm(
        request.POST or None, request.FILES or None, research=research
    )
    if form.is_valid():
        file = form.save()
        messages.success(request, f"Файл «{file.name}» загружен.")
        return redirect(research)
    return render(
        request,
        "files/file_upload.html",
        {"form": form, "research": research},
    )


@require_POST
def file_change_status(request, file_id):
    """Архивировать, удалить или восстановить файл (только POST + CSRF)."""
    file = get_object_or_404(ResearchFile, pk=file_id)
    form = FileStatusForm(request.POST)
    if not form.is_valid():
        messages.error(request, "Некорректный статус файла.")
    else:
        new_status = form.cleaned_data["status"]
        if (
            new_status == ResearchFile.Status.ACTIVE
            and ResearchFile.objects.name_taken(
                file.research, file.name, exclude_pk=file.pk
            )
        ):
            messages.error(
                request,
                f"Нельзя восстановить «{file.name}»: в исследовании уже "
                "есть доступный файл с таким именем.",
            )
        else:
            file.status = new_status
            file.save(update_fields=["status"])
            messages.success(
                request,
                f"Статус файла «{file.name}»: {file.get_status_display()}.",
            )
    return redirect(request.POST.get("next") or file.get_absolute_url())
