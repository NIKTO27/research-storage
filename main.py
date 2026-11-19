"""Сервис хранения результатов исследований — начальный сценарий (ПР1).

Проверка возможности загрузки файла результата к исследованию.
"""
from datetime import date

research_title = "Влияние температуры на рост бактерий"
category = "Биология"
author = "Анна Смирнова"
research_date = date(2026, 3, 15)

file_name = "Results_Measurements.CSV"
file_size_kb = "2048"  # размер приходит строкой, как из формы ввода

MAX_FILE_SIZE_KB = 51200  # 50 МБ


def get_extension(name):
    """Вернуть расширение файла в нижнем регистре."""
    if "." not in name:
        return ""
    return name.rsplit(".", 1)[1].lower()


def is_extension_allowed(extension):
    """Проверить, что формат файла разрешён для хранения."""
    if extension == "pdf" or extension == "docx":
        return True
    elif extension == "xlsx" or extension == "csv" or extension == "txt":
        return True
    elif extension == "zip" or extension == "py" or extension == "ipynb":
        return True
    return False


def check_file_size(size_kb):
    """Проверить размер файла (size_kb — строка или число)."""
    size_kb = int(size_kb)
    if size_kb <= 0:
        return "Ошибка: пустой файл"
    elif size_kb > MAX_FILE_SIZE_KB:
        return f"Файл слишком большой: {size_kb / 1024:.1f} МБ"
    return "Размер файла допустим"


def get_upload_status(is_allowed, is_size_ok):
    """Вернуть итоговый статус загрузки файла."""
    if is_allowed and is_size_ok:
        return "Файл можно загрузить"
    return "Файл не может быть загружен"


def get_research_age(started, today):
    """Сколько дней прошло с даты исследования."""
    days = (today - started).days
    if days < 0:
        return "Исследование запланировано"
    return f"Исследование проведено {days} дн. назад"


today = date(2026, 9, 1)
extension = get_extension(file_name)
size_status = check_file_size(file_size_kb)
allowed = is_extension_allowed(extension)

print(f"Исследование: {research_title}")
print(f"Категория: {category}, автор: {author}")
print(get_research_age(research_date, today))
print(f"Файл: {file_name} (формат: {extension}, {file_size_kb} КБ)")
print("Формат разрешён" if allowed else "Формат не поддерживается")
print(size_status)
print(get_upload_status(allowed, size_status == "Размер файла допустим"))
