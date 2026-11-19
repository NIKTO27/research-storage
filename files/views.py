from django.shortcuts import render

from db.database import fetch_all, fetch_one

FILE_SELECT = """
    SELECT files.id, files.name, files.extension, files.uploaded_at,
           files.is_deleted, files.size_kb,
           files.size_kb * 1024 AS size_bytes,
           files.size_kb >= 10240 AS is_large,
           researches.id AS research_id, researches.title AS research_title,
           authors.name AS author_name, categories.name AS category_name
    FROM files
    JOIN researches ON researches.id = files.research_id
    JOIN authors ON authors.id = researches.author_id
    JOIN categories ON categories.id = researches.category_id
"""


def file_list(request):
    files = fetch_all(FILE_SELECT + " ORDER BY files.uploaded_at DESC")
    return render(request, "files/file_list.html", {"files": files})


def file_detail(request, file_id):
    file = fetch_one(FILE_SELECT + " WHERE files.id = ?", [file_id])
    if file is None:
        return render(request, "files/not_found.html", status=404)
    return render(request, "files/file_detail.html", {"file": file})


def parse_int(value, default):
    try:
        return int(value)
    except (TypeError, ValueError):
        return default


def file_search(request):
    """Поиск действующих файлов по формату и диапазону размера."""
    extensions = [
        row["extension"] for row in fetch_all(
            "SELECT DISTINCT extension FROM files ORDER BY extension"
        )
    ]
    extension = request.GET.get("ext", "")
    min_kb = parse_int(request.GET.get("min_kb"), 0)
    max_kb = parse_int(request.GET.get("max_kb"), 51200)
    files = []
    if extension:
        files = fetch_all(
            FILE_SELECT
            + """
            WHERE files.is_deleted = 0
              AND files.extension = ?
              AND files.size_kb BETWEEN ? AND ?
            ORDER BY files.size_kb DESC
            """,
            [extension, min_kb, max_kb],
        )
    context = {
        "extensions": extensions,
        "extension": extension,
        "min_kb": min_kb,
        "max_kb": max_kb,
        "files": files,
    }
    return render(request, "files/file_search.html", context)
