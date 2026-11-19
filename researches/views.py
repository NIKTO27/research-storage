from django.db.models import Avg, Count, Max, Q, Sum
from django.contrib import messages
from django.shortcuts import get_object_or_404, redirect, render

from authors.models import Author
from categories.models import Category
from files.models import ResearchFile
from homepage.utils import paginate, text_search

from .forms import ResearchFilterForm, ResearchForm
from .models import Research

SORT_FIELDS = {
    "new": "-research_date",
    "old": "research_date",
    "title": "title",
    "files": "-files_count",
    "size": "-files_size",
}


def filter_researches(researches, data):
    """Применить очищенные данные формы фильтрации."""
    researches = text_search(researches, data["q"], "title", "description")
    if data["category"]:
        researches = researches.filter(category=data["category"])
    if data["author"]:
        researches = researches.filter(author=data["author"])
    if data["date_from"]:
        researches = researches.filter(research_date__gte=data["date_from"])
    if data["date_to"]:
        researches = researches.filter(research_date__lte=data["date_to"])
    if data["has_files"] == "yes":
        researches = researches.filter(files_count__gt=0)
    elif data["has_files"] == "no":
        researches = researches.filter(files_count=0)
    return researches.order_by(
        SORT_FIELDS.get(data["sort"], "-research_date"), "title"
    )


def research_list(request):
    """Исследования: форма фильтрации, сортировка, пагинация."""
    form = ResearchFilterForm(request.GET or None)
    researches = Research.objects.with_related().with_file_stats().order_by(
        "-research_date", "title"
    )
    if form.is_valid():
        researches = filter_researches(researches, form.cleaned_data)
    context = {"form": form, "page_obj": paginate(request, researches, 6)}
    return render(request, "researches/research_list.html", context)


def research_create(request):
    """Новое исследование: GET — пустая форма, POST — сохранение."""
    form = ResearchForm(request.POST or None)
    if form.is_valid():
        research = form.save()
        messages.success(request, f"Исследование «{research}» создано.")
        return redirect(research)
    return render(
        request, "researches/research_form.html", {"form": form}
    )


def research_update(request, slug):
    """Редактирование исследования (ModelForm с instance)."""
    research = get_object_or_404(Research, slug=slug)
    form = ResearchForm(request.POST or None, instance=research)
    if form.is_valid():
        form.save()
        messages.success(request, "Изменения сохранены.")
        return redirect(research)
    return render(
        request,
        "researches/research_form.html",
        {"form": form, "research": research},
    )


def research_detail(request, slug):
    research = get_object_or_404(
        Research.objects.with_related().with_file_stats(), slug=slug
    )
    context = {
        "research": research,
        "files": research.files.order_by("status", "name"),
        "same_category": Research.objects.in_category(research.category)
        .exclude(pk=research.pk)[:5],
    }
    return render(request, "researches/research_detail.html", context)


def statistics(request):
    """Статистика хранилища средствами ORM."""
    active = Q(status=ResearchFile.Status.ACTIVE)
    category_active = Q(researches__files__status=ResearchFile.Status.ACTIVE)
    context = {
        "totals": ResearchFile.objects.aggregate(
            files_total=Count("id"),
            files_active=Count("id", filter=active),
            files_archived=Count(
                "id", filter=Q(status=ResearchFile.Status.ARCHIVED)
            ),
            files_deleted=Count(
                "id", filter=Q(status=ResearchFile.Status.DELETED)
            ),
            total_kb=Sum("size_kb", filter=active, default=0),
            largest_kb=Max("size_kb", default=0),
        ),
        "by_category": Category.objects.annotate(
            researches_count=Count("researches", distinct=True),
            files_count=Count("researches__files", filter=category_active),
            total_kb=Sum(
                "researches__files__size_kb",
                filter=category_active,
                default=0,
            ),
        ).order_by("-researches_count", "name"),
        "by_author": Author.objects.annotate(
            researches_count=Count("researches"),
        ).order_by("-researches_count", "name"),
        "productive": Author.objects.annotate(
            researches_count=Count("researches"),
        ).filter(researches_count__gt=2),
        "by_extension": ResearchFile.objects.active().values("extension")
        .annotate(
            files_count=Count("id"),
            total_kb=Sum("size_kb"),
            avg_kb=Avg("size_kb"),
            large_count=Count("id", filter=Q(is_large=True)),
        ).order_by("-files_count", "extension"),
        "without_files": Research.objects.without_files().only(
            "id", "title", "slug"
        ),
    }
    return render(request, "researches/statistics.html", context)
