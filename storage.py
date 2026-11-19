"""Сохранение и загрузка объектов проекта в JSON-файлах."""
import json
from typing import List

from models import Author, Category, Research, ResearchFile
from models.authors import find_author_by_id
from models.categories import find_category_by_id
from models.researches import find_research_by_id


def _load_list(filename) -> list[dict]:
    """Прочитать список записей из JSON-файла."""
    try:
        with open(filename, encoding="utf-8") as file:
            data = json.load(file)
    except FileNotFoundError:
        print(f"Файл {filename} не найден, будет создан новый")
        return []
    except json.JSONDecodeError:
        print(f"Файл {filename} повреждён, данные не загружены")
        return []
    return data if isinstance(data, list) else []


def _save_list(filename, data: list[dict]) -> None:
    """Записать список записей в JSON-файл."""
    with open(filename, "w", encoding="utf-8") as file:
        json.dump(data, file, ensure_ascii=False, indent=4)


def load_categories(filename) -> List[Category]:
    return [Category.from_data(item) for item in _load_list(filename)]


def load_authors(filename) -> List[Author]:
    authors = []
    for item in _load_list(filename):
        try:
            authors.append(Author.from_data(item))
        except KeyError:
            print(f"Пропущена некорректная запись автора: {item}")
    return authors


def load_researches(
    filename, categories: List[Category], authors: List[Author]
) -> List[Research]:
    """Преобразовать данные JSON в объекты Research со ссылками."""
    researches = []
    for item in _load_list(filename):
        category = find_category_by_id(categories, item.get("category_id"))
        author = find_author_by_id(authors, item.get("author_id"))
        if category is None or author is None:
            print(f"Пропущено исследование с неизвестными ссылками: {item}")
            continue
        researches.append(Research(
            item["id"], item["title"], category, author,
            item["research_date"], item.get("description", ""),
        ))
    return researches


def load_files(filename, researches: List[Research]) -> List[ResearchFile]:
    """Преобразовать данные JSON в объекты ResearchFile."""
    files = []
    for item in _load_list(filename):
        research = find_research_by_id(researches, item.get("research_id"))
        if research is None:
            print(f"Пропущен файл без исследования: {item}")
            continue
        try:
            files.append(ResearchFile(
                item["id"], research, item["name"], item["size_kb"],
                item["uploaded_at"], item.get("is_deleted", False),
            ))
        except ValueError as error:
            print(f"Пропущен файл {item.get('name')}: {error}")
    return files


def save_authors(filename, authors: List[Author]) -> None:
    _save_list(filename, [a.to_data() for a in authors])


def save_researches(filename, researches: List[Research]) -> None:
    _save_list(filename, [r.to_data() for r in researches])


def save_files(filename, files: List[ResearchFile]) -> None:
    _save_list(filename, [f.to_data() for f in files])
