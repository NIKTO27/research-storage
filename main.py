"""Сервис хранения результатов исследований — консольное приложение (ПР2)."""
from files import (
    add_file,
    get_research_files,
    get_total_size,
    get_upload_status,
    is_extension_allowed,
    is_size_allowed,
    remove_file,
)
from researches import (
    add_research,
    filter_researches_by_category,
    filter_researches_by_period,
    find_research,
    get_categories,
    sort_researches,
)
from storage import load_files, load_researches, save_files, save_researches
from utils import input_date, input_int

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
0. Выход"""


def show_researches(researches: list[dict]) -> None:
    """Вывести список исследований."""
    if not researches:
        print("Исследования не найдены")
        return
    for research in researches:
        print(
            f"{research['id']:>3}. {research['title']} "
            f"[{research['category']}] — {research['author']}, "
            f"{research['research_date']}"
        )


def show_files(files: list[dict]) -> None:
    """Вывести список файлов и их суммарный размер."""
    if not files:
        print("Файлов нет")
        return
    for file in files:
        print(f"#{file['id']}: {file['name']} ({file['size_kb']} КБ)")
    print(f"Всего: {get_total_size(files) / 1024:.1f} МБ")


def select_research(researches: dict[int, dict]) -> int | None:
    """Запросить идентификатор исследования и проверить его наличие."""
    research_id = input_int("ID исследования: ")
    if research_id not in researches:
        print("Исследование не найдено")
        return None
    return research_id


def main() -> None:
    """Точка запуска: меню приложения."""
    researches = load_researches(RESEARCHES_FILE)
    files = load_files(FILES_FILE)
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
            print("Категории:", ", ".join(sorted(get_categories(researches))))
            show_researches(list(
                filter_researches_by_category(researches, input("Категория: "))
            ))
        elif choice == "4":
            show_researches(filter_researches_by_period(
                researches, input_date("С даты: "), input_date("По дату: ")
            ))
        elif choice == "5":
            research_id = select_research(researches)
            if research_id is not None:
                show_files(get_research_files(files, research_id))
        elif choice == "6":
            name = input("Имя файла: ")
            size_kb = input_int("Размер, КБ: ")
            print(get_upload_status(
                is_extension_allowed(name), is_size_allowed(size_kb)
            ))
        elif choice == "7":
            research_id = select_research(researches)
            if research_id is not None:
                try:
                    file = add_file(
                        files, research_id, input("Имя файла: "),
                        input_int("Размер, КБ: "),
                    )
                except ValueError as error:
                    print(f"Ошибка: {error}")
                else:
                    save_files(FILES_FILE, files)
                    print(f"Файл добавлен: #{file['id']}")
        elif choice == "8":
            if remove_file(files, input_int("ID файла: ")):
                save_files(FILES_FILE, files)
                print("Файл удалён")
            else:
                print("Файл не найден")
        elif choice == "9":
            try:
                add_research(
                    researches,
                    input("Название: "),
                    input("Категория: "),
                    input("Автор: "),
                    input_date("Дата (ДД.ММ.ГГГГ): "),
                    input("Описание: "),
                )
            except ValueError as error:
                print(f"Ошибка: {error}")
            else:
                save_researches(RESEARCHES_FILE, researches)
                print("Исследование добавлено")
        else:
            print("Неизвестная команда")


if __name__ == "__main__":
    main()
