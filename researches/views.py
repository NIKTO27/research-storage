from django.db.models import Avg, Count, Max, Q, Sum
from django.shortcuts import get_object_or_404, render

from authors.models import Author
from categories.models import Category
from files.models import ResearchFile
from homepage.utils import paginate, parse_date, parse_int, text_search

from .models import Research

SORT_OPTIONS = {
    "new": ("-research_date", "Сначала новые"),
    "old": ("research_date", "Сначала старые"),
    "title": ("title", "По названию"),
    "files": ("-files_count", "По количеству файлов"),
    "size": ("-files_size", "По объёму файлов"),
}
ACTIVE_FILES = Q(files__is_deleted=False)


def with_file_stats(queryset):
    """Добавить к исследованиям число и объём действующих файлов."""
    return queryset.annotate(
        files_count=Count("files", filter=ACTIVE_FILES),
        files_size=Sum("files__size_kb", filter=ACTIVE_FILES, default=0),
    )


def research_list(request):
    """Исследования: поиск, фильтры, сортировка, пагинация."""
    researches = with_file_stats(
        Research.objects.select_related("category", "author")
    )
    researches = text_search(
        researches, request.GET.get("q"), "title", "description"
    )
    category_id = parse_int(request.GET.get("category"))
    if category_id:
        researches = researches.filter(category_id=category_id)
    author_id = parse_int(request.GET.get("author"))
    if author_id:
        researches = researches.filter(author_id=author_id)
    date_from = parse_date(request.GET.get("date_from"))
    date_to = parse_date(request.GET.get("date_to"))
    if date_from:
        researches = researches.filter(research_date__gte=date_from)
    if date_to:
        researches = researches.filter(research_date__lte=date_to)
    has_files = request.GET.get("has_files")
    if has_files == "yes":
        researches = researches.filter(files_count__gt=0)
    elif has_files == "no":
        researches = researches.filter(files_count=0)

    sort = request.GET.get("sort", "new")
    if sort not in SORT_OPTIONS:
        sort = "new"
    researches = researches.order_by(SORT_OPTIONS[sort][0], "title")

    context = {
        "page_obj": paginate(request, researches, 6),
        "categories": Category.objects.only("id", "name"),
        "authors": Author.objects.only("id", "name"),
        "sort_options": {k: v[1] for k, v in SORT_OPTIONS.items()},
        "filters": request.GET,
    }
    return render(request, "researches/research_list.html", context)


def research_detail(request, research_id):
    research = get_object_or_404(
        with_file_stats(
            Research.objects.select_related("category", "author")
        ),
        pk=research_id,
    )
    context = {
        "research": research,
        "files": research.files.order_by("is_deleted", "name"),
        "same_category": Research.objects.filter(
            category=research.category
        ).exclude(pk=research.pk)[:5],
    }
    return render(request, "researches/research_detail.html", context)


def statistics(request):
    """Статистика хранилища средствами ORM."""
    active_files = ResearchFile.objects.filter(is_deleted=False)
    context = {
        "totals": ResearchFile.objects.aggregate(
            files_total=Count("id"),
            files_active=Count("id", filter=Q(is_deleted=False)),
            total_kb=Sum("size_kb", filter=Q(is_deleted=False), default=0),
            largest_kb=Max("size_kb", default=0),
        ),
        "by_category": Category.objects.annotate(
            researches_count=Count("researches", distinct=True),
            files_count=Count(
                "researches__files",
                filter=Q(researches__files__is_deleted=False),
            ),
            total_kb=Sum(
                "researches__files__size_kb",
                filter=Q(researches__files__is_deleted=False),
                default=0,
            ),
        ).order_by("-researches_count", "name"),
        "by_author": Author.objects.annotate(
            researches_count=Count("researches"),
        ).order_by("-researches_count", "name"),
        "productive": Author.objects.annotate(
            researches_count=Count("researches"),
        ).filter(researches_count__gt=2),
        "by_extension": active_files.values("extension").annotate(
            files_count=Count("id"),
            total_kb=Sum("size_kb"),
            avg_kb=Avg("size_kb"),
        ).order_by("-files_count", "extension"),
        "without_files": Research.objects.exclude(
            pk__in=active_files.values("research_id")
        ).only("id", "title"),
    }
    return render(request, "researches/statistics.html", context)
