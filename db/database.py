"""Подключение Python к базе данных SQLite проекта."""
import sqlite3
from contextlib import closing
from datetime import date
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent
DB_PATH = BASE_DIR / "data" / "research.sqlite"
SQL_DIR = BASE_DIR / "sql"
DATE_FIELDS = ("research_date", "uploaded_at")


def get_connection() -> sqlite3.Connection:
    """Открыть соединение с включённой проверкой внешних ключей."""
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON")
    return conn


def fetch_all(sql: str, params: tuple | list = ()) -> list[dict]:
    """Выполнить SELECT и вернуть строки в виде словарей.

    Поля-даты (ГГГГ-ММ-ДД) преобразуются в объекты date, чтобы в
    шаблонах работал фильтр date.
    """
    with closing(get_connection()) as conn:
        rows = conn.execute(sql, params).fetchall()
    result = []
    for row in rows:
        item = dict(row)
        for field in DATE_FIELDS:
            if isinstance(item.get(field), str):
                item[field] = date.fromisoformat(item[field])
        result.append(item)
    return result


def fetch_one(sql: str, params: tuple | list = ()) -> dict | None:
    """Выполнить SELECT и вернуть первую строку или None."""
    rows = fetch_all(sql, params)
    return rows[0] if rows else None


def create_schema() -> None:
    """Создать таблицы по скрипту sql/schema.sql."""
    script = (SQL_DIR / "schema.sql").read_text(encoding="utf-8")
    with closing(get_connection()) as conn:
        conn.executescript(script)
