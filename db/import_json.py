"""Перенос данных из JSON-файлов (ПР2–ПР3) в базу SQLite (ПР7).

Запуск из корня проекта:
    python -m db.import_json
"""
from contextlib import closing

from db.database import BASE_DIR, DB_PATH, create_schema, get_connection
from storage import load_authors, load_categories, load_files
from storage import load_researches

DATA_DIR = BASE_DIR / "data"


def import_data() -> dict[str, int]:
    """Создать схему и перенести все сущности в порядке зависимостей."""
    categories = load_categories(DATA_DIR / "categories.json")
    authors = load_authors(DATA_DIR / "authors.json")
    researches = load_researches(
        DATA_DIR / "researches.json", categories, authors
    )
    files = load_files(DATA_DIR / "files.json", researches)

    create_schema()
    with closing(get_connection()) as conn, conn:
        conn.executemany(
            "INSERT INTO categories (id, name, description) VALUES (?, ?, ?)",
            [(c.id, c.name, c.description) for c in categories],
        )
        conn.executemany(
            "INSERT INTO authors (id, name, email, organization) "
            "VALUES (?, ?, ?, ?)",
            [(a.id, a.name, a.email, a.organization) for a in authors],
        )
        conn.executemany(
            "INSERT INTO researches (id, title, category_id, author_id, "
            "research_date, description) VALUES (?, ?, ?, ?, ?, ?)",
            [
                (r.id, r.title, r.category.id, r.author.id,
                 r.research_date, r.description)
                for r in researches
            ],
        )
        conn.executemany(
            "INSERT INTO files (id, research_id, name, extension, size_kb, "
            "uploaded_at, is_deleted) VALUES (?, ?, ?, ?, ?, ?, ?)",
            [
                (f.id, f.research.id, f.name, f.extension, f.size_kb,
                 f.uploaded_at, int(f.is_deleted))
                for f in files
            ],
        )
    return {
        "categories": len(categories),
        "authors": len(authors),
        "researches": len(researches),
        "files": len(files),
    }


if __name__ == "__main__":
    counts = import_data()
    print(f"База данных: {DB_PATH}")
    for table, count in counts.items():
        print(f"{table}: перенесено {count} записей")
