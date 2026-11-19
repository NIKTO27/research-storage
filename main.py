"""Сервис хранения результатов исследований — консоль (ПР3, объекты)."""
from typing import List, Optional

from models import Research, ResearchFile
from models.authors import add_author, find_author, find_author_by_id
from models.authors import show_authors
from models.categories import find_category_by_id, find_category_by_name
from models.files import (
    add_file,
    delete_file,
    get_research_files,
    get_total_size,
    get_upload_status,
)
from models.researches import (
    add_research,
    filter_researches_by_category,
    filter_researches_by_period,
    find_research,
    find_research_by_id,
    sort_researches,
)
from storage import (
    load_authors,
    load_categories,
    load_files,
    load_researches,
    save_authors,
    save_files,
    save_researches,
)
from utils import input_date, input_int

CATEGORIES_FILE = "data/categories.json"
AUTHORS_FILE = "data/authors.json"
RESEARCHES_FILE = "data/researches.json"
FILES_FILE = "data/files.json"

MENU = """
=== Хранилище результатов исследований ===
1. Показать исследования
2. Найти исследование
3. Исследования категории
4. Исследования за период
5. Файлы исследования
6. Проверить файл перед загрузкой
7. Добавить файл
8. Удалить файл
9. Добавить исследование
10. Показать авторов
11. Найти автора
12. Добавить автора
0. Выход"""


def show_researches(researches: List[Research]) -> None:
    """Вывести информацию об объектах Research."""
    if not researches:
        print("Исследования не найдены")
    for research in researches:
        print(f"{research.id:>3}. {research}")


def show_files(files: List[ResearchFile]) -> None:
    """Вывести файлы и их суммарный размер."""
    if not files:
        print("Файлов нет")
        return
    for file in files:
        mark = " [большой]" if file.is_large() else ""
        print(f"{file}{mark}")
    print(f"Всего: {get_total_size(files) / 1024:.1f} МБ")


def select_research(researches: List[Research]) -> Optional[Research]:
    research = find_research_by_id(researches, input_int("ID исследования: "))
    if research is None:
        print("Исследование не найдено")
    return research


def main() -> None:
    """Точка запуска: меню приложения."""
    categories = load_categories(CATEGORIES_FILE)
    authors = load_authors(AUTHORS_FILE)
    researches = load_researches(RESEARCHES_FILE, categories, authors)
    files = load_files(FILES_FILE, researches)
    while True:
        print(MENU)
        choice = input("Выберите действие: ").strip()
        if choice == "0":
            break
        elif choice == "1":
            show_researches(sort_researches(researches))
        elif choice == "2":
            show_researches(find_research(researches, input("Запрос: ")))
        elif choice == "3":
            print("Категории:", ", ".join(c.name for c in categories))
            category = find_category_by_name(categories, input("Категория: "))
            if category is None:
                print("Категория не найдена")
            else:
                show_researches(list(
                    filter_researches_by_category(researches, category)
                ))
        elif choice == "4":
            show_researches(filter_researches_by_period(
                researches, input_date("С даты: "), input_date("По дату: ")
            ))
        elif choice == "5":
            research = select_research(researches)
            if research:
                show_files(get_research_files(files, research))
        elif choice == "6":
            name = input("Имя файла: ")
            size_kb = input_int("Размер, КБ: ")
            print(get_upload_status(
                ResearchFile.validate_extension(name),
                ResearchFile.validate_size(size_kb),
            ))
        elif choice == "7":
            research = select_research(researches)
            if research:
                try:
                    file = add_file(
                        files, research, input("Имя файла: "),
                        input_int("Размер, КБ: "),
                    )
                except ValueError as error:
                    print(f"Ошибка: {error}")
                else:
                    if file is None:
                        print("Файл с таким именем уже есть в исследовании")
                    else:
                        save_files(FILES_FILE, files)
                        print(f"Добавлен: {file}")
        elif choice == "8":
            if delete_file(files, input_int("ID файла: ")):
                save_files(FILES_FILE, files)
                print("Файл помечен удалённым")
            else:
                print("Действующий файл не найден")
        elif choice == "9":
            category = find_category_by_id(
                categories, input_int("ID категории: ")
            )
            author = find_author_by_id(authors, input_int("ID автора: "))
            if category is None or author is None:
                print("Категория или автор не найдены")
                continue
            try:
                research = add_research(
                    researches, input("Название: "), category, author,
                    input_date("Дата (ДД.ММ.ГГГГ): "), input("Описание: "),
                )
            except ValueError as error:
                print(f"Ошибка: {error}")
            else:
                save_researches(RESEARCHES_FILE, researches)
                print(f"Добавлено: {research}")
        elif choice == "10":
            show_authors(authors)
        elif choice == "11":
            show_authors(find_author(authors, input("Имя или e-mail: ")))
        elif choice == "12":
            try:
                add_author(
                    authors, input("Имя: "), input("E-mail: "),
                    input("Организация: "),
                )
            except ValueError as error:
                print(f"Ошибка: {error}")
            else:
                save_authors(AUTHORS_FILE, authors)
                print("Автор добавлен")
        else:
            print("Неизвестная команда")


if __name__ == "__main__":
    main()
