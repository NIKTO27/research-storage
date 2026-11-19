from django.db.models import Count, Prefetch, Q, Sum
from django.shortcuts import get_object_or_404, render

from homepage.utils import text_search
from researches.models import Research

from .models import Author

ACTIVE = Q(researches__files__status="active")


def author_list(request):
    authors = Author.objects.annotate(
        researches_count=Count("researches", distinct=True),
        files_count=Count("researches__files", filter=ACTIVE),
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
                .with_file_stats(),
            )
        ).annotate(
            total_kb=Sum("researches__files__size_kb", filter=ACTIVE,
                         default=0),
        ),
        pk=author_id,
    )
    return render(request, "authors/author_detail.html", {"author": author})
