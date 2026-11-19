from django.shortcuts import render

from db.database import fetch_all, fetch_one

RESEARCH_SELECT = """
    SELECT researches.id, researches.title, researches.research_date,
           researches.description,
           categories.name AS category_name,
           authors.name AS author_name, authors.email AS author_email,
           COUNT(files.id) AS files_count,
           COALESCE(SUM(files.size_kb), 0) * 1024 AS files_size_bytes
    FROM researches
    JOIN categories ON categories.id = researches.category_id
    JOIN authors ON authors.id = researches.author_id
    LEFT JOIN files ON files.research_id = researches.id
                   AND files.is_deleted = 0
"""
GROUP_BY = " GROUP BY researches.id "


def research_list(request):
    researches = fetch_all(
        RESEARCH_SELECT + GROUP_BY + "ORDER BY researches.research_date DESC"
    )
    return render(
        request, "researches/research_list.html", {"researches": researches}
    )


def research_detail(request, research_id):
    research = fetch_one(
        RESEARCH_SELECT + " WHERE researches.id = ?" + GROUP_BY,
        [research_id],
    )
    if research is None:
        return render(request, "researches/not_found.html", status=404)
    files = fetch_all(
        """
        SELECT id, name, extension, size_kb * 1024 AS size_bytes,
               uploaded_at, is_deleted
        FROM files
        WHERE research_id = ?
        ORDER BY uploaded_at
        """,
        [research_id],
    )
    return render(
        request,
        "researches/research_detail.html",
        {
            "research": research,
            "files": files,
            "total_size_bytes": research["files_size_bytes"],
        },
    )


def statistics(request):
    """Статистика хранилища: агрегатные функции и группировка."""
    context = {
        "totals": fetch_one(
            """
            SELECT COUNT(*) AS files_total,
                   COALESCE(SUM(CASE WHEN is_deleted = 0
                                THEN 1 ELSE 0 END), 0) AS files_active,
                   COALESCE(SUM(CASE WHEN is_deleted = 0
                                THEN size_kb ELSE 0 END), 0) * 1024
                       AS size_bytes,
                   COALESCE(MAX(size_kb), 0) * 1024 AS largest_bytes
            FROM files
            """
        ),
        "by_category": fetch_all(
            """
            SELECT categories.name AS category_name,
                   COUNT(DISTINCT researches.id) AS researches_count,
                   COUNT(files.id) AS files_count,
                   COALESCE(SUM(files.size_kb), 0) * 1024 AS size_bytes
            FROM categories
            LEFT JOIN researches ON researches.category_id = categories.id
            LEFT JOIN files ON files.research_id = researches.id
                           AND files.is_deleted = 0
            GROUP BY categories.id, categories.name
            ORDER BY researches_count DESC, categories.name
            """
        ),
        "by_author": fetch_all(
            """
            SELECT authors.name AS author_name,
                   COUNT(researches.id) AS researches_count
            FROM authors
            LEFT JOIN researches ON researches.author_id = authors.id
            GROUP BY authors.id, authors.name
            ORDER BY researches_count DESC, authors.name
            """
        ),
        "productive": fetch_all(
            """
            SELECT authors.name AS author_name,
                   COUNT(researches.id) AS researches_count
            FROM authors
            JOIN researches ON researches.author_id = authors.id
            GROUP BY authors.id, authors.name
            HAVING COUNT(researches.id) > ?
            """,
            [2],
        ),
        "by_extension": fetch_all(
            """
            SELECT extension, COUNT(*) AS files_count,
                   SUM(size_kb) * 1024 AS size_bytes,
                   ROUND(AVG(size_kb), 1) AS avg_kb
            FROM files
            WHERE is_deleted = 0
            GROUP BY extension
            ORDER BY files_count DESC, extension
            """
        ),
        "without_files": fetch_all(
            """
            SELECT id, title FROM researches
            WHERE id NOT IN (
                SELECT research_id FROM files WHERE is_deleted = 0
            )
            ORDER BY title
            """
        ),
    }
    return render(request, "researches/statistics.html", context)
