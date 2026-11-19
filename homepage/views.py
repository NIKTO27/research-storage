from django.shortcuts import render

from models.files import get_total_size
from researches.views import load_all


def index(request):
    researches, files = load_all()
    active_files = [f for f in files if not f.is_deleted]
    context = {
        "researches_count": len(researches),
        "files_count": len(active_files),
        "total_size_bytes": get_total_size(active_files) * 1024,
        "authors_count": len({r.author.id for r in researches}),
    }
    return render(request, "homepage/index.html", context)


def page_not_found(request, exception):
    return render(request, "404.html", status=404)
