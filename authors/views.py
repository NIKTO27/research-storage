from django.db.models import Count, Prefetch, Q, Sum
from django.shortcuts import get_object_or_404, render

from homepage.utils import text_search
from researches.models import Research

from .models import Author


def author_list(request):
    authors = Author.objects.annotate(
        researches_count=Count("researches", distinct=True),
        files_count=Count(
            "researches__files",
            filter=Q(researches__files__is_deleted=False),
        ),
    )
    authors = text_search(
        authors, request.GET.get("q"), "name", "email", "organization"
    )
    return render(
        request,
        "authors/author_list.html",
        {"authors": authors, "query": request.GET.get("q", "")},
    )


def author_detail(request, author_id):
    author = get_object_or_404(
        Author.objects.prefetch_related(
            Prefetch(
                "researches",
                queryset=Research.objects.select_related("category")
                .annotate(files_count=Count(
                    "files", filter=Q(files__is_deleted=False)
                )),
            )
        ),
        pk=author_id,
    )
    total_kb = author.researches.filter(
        files__is_deleted=False
    ).aggregate(total=Sum("files__size_kb", default=0))["total"]
    return render(
        request,
        "authors/author_detail.html",
        {"author": author, "total_bytes": total_kb * 1024},
    )
