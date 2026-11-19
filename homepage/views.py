from django.shortcuts import render

from db.database import fetch_one


def index(request):
    context = fetch_one(
        """
        SELECT
            (SELECT COUNT(*) FROM researches) AS researches_count,
            (SELECT COUNT(*) FROM files WHERE is_deleted = 0) AS files_count,
            (SELECT COALESCE(SUM(size_kb), 0) * 1024 FROM files
             WHERE is_deleted = 0) AS total_size_bytes,
            (SELECT COUNT(*) FROM authors) AS authors_count
        """
    )
    return render(request, "homepage/index.html", context)


def page_not_found(request, exception):
    return render(request, "404.html", status=404)
