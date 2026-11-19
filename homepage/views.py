from django.db.models import Sum
from django.shortcuts import render

from authors.models import Author
from files.models import ResearchFile
from researches.models import Research


def index(request):
    active_files = ResearchFile.objects.filter(is_deleted=False)
    total_kb = active_files.aggregate(total=Sum("size_kb", default=0))
    context = {
        "researches_count": Research.objects.count(),
        "files_count": active_files.count(),
        "total_size_bytes": total_kb["total"] * 1024,
        "authors_count": Author.objects.count(),
        "latest_files": active_files.select_related("research")
        .order_by("-uploaded_at")[:5],
    }
    return render(request, "homepage/index.html", context)


def page_not_found(request, exception):
    return render(request, "404.html", status=404)
