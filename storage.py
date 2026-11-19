"""Сохранение и загрузка данных проекта в JSON-файлах."""
import json


def _load_list(filename: str) -> list[dict]:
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


def _save_list(filename: str, data: list[dict]) -> None:
    """Записать список записей в JSON-файл."""
    with open(filename, "w", encoding="utf-8") as file:
        json.dump(data, file, ensure_ascii=False, indent=4)


def load_researches(filename: str) -> dict[int, dict]:
    """Загрузить исследования и вернуть словарь {id: исследование}."""
    return {item["id"]: item for item in _load_list(filename)}


def save_researches(filename: str, researches: dict[int, dict]) -> None:
    """Сохранить исследования в JSON-файл."""
    _save_list(filename, list(researches.values()))


def load_files(filename: str) -> list[dict]:
    """Загрузить список файлов."""
    return _load_list(filename)


def save_files(filename: str, files: list[dict]) -> None:
    """Сохранить список файлов."""
    _save_list(filename, files)
