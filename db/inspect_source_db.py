"""Инспекция исходной базы ПР7 перед переносом в Django ORM.

Запуск: python -m db.inspect_source_db
"""
import sqlite3
from contextlib import closing

from db.database import DB_PATH

CHECKS = {
    "Исследования с неизвестной категорией":
        "SELECT COUNT(*) FROM researches "
        "WHERE category_id NOT IN (SELECT id FROM categories)",
    "Исследования с неизвестным автором":
        "SELECT COUNT(*) FROM researches "
        "WHERE author_id NOT IN (SELECT id FROM authors)",
    "Файлы без исследования":
        "SELECT COUNT(*) FROM files "
        "WHERE research_id NOT IN (SELECT id FROM researches)",
}


def main() -> None:
    if not DB_PATH.exists():
        raise FileNotFoundError(f"Исходная база не найдена: {DB_PATH}")
    with closing(sqlite3.connect(DB_PATH)) as connection:
        connection.row_factory = sqlite3.Row
        tables = connection.execute(
            "SELECT name FROM sqlite_master "
            "WHERE type = 'table' AND name NOT LIKE 'sqlite_%' ORDER BY name"
        ).fetchall()
        for table in tables:
            name = table["name"]
            count = connection.execute(
                f"SELECT COUNT(*) FROM {name}"
            ).fetchone()[0]
            print(f"Таблица {name}: {count} записей")
            for column in connection.execute(f"PRAGMA table_info({name})"):
                print(f"    {column['name']}: {column['type']}")
        for title, sql in CHECKS.items():
            print(f"{title}: {connection.execute(sql).fetchone()[0]}")


if __name__ == "__main__":
    main()
