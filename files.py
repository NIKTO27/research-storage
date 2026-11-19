"""Функции для работы с файлами результатов исследований."""
from datetime import date

ALLOWED_EXTENSIONS = {
    "pdf", "docx", "xlsx", "csv", "txt", "zip", "py", "ipynb", "png", "jpg",
}
MAX_FILE_SIZE_KB = 51200  # 50 МБ


def get_extension(name: str) -> str:
    """Вернуть расширение файла в нижнем регистре."""
    return name.rsplit(".", 1)[1].lower() if "." in name else ""


def is_extension_allowed(name: str) -> bool:
    """Проверить, что формат файла разрешён."""
    return get_extension(name) in ALLOWED_EXTENSIONS


def is_size_allowed(size_kb: int) -> bool:
    """Проверить размер файла."""
    return 0 < size_kb <= MAX_FILE_SIZE_KB


def is_name_free(files: list[dict], research_id: int, name: str) -> bool:
    """Имя файла не должно повторяться внутри одного исследования."""
    for file in files:
        if (
            file["research_id"] == research_id
            and file["name"].lower() == name.lower()
        ):
            return False
    return True


def add_file(
    files: list[dict],
    research_id: int,
    name: str,
    size_kb: int,
) -> dict:
    """Проверить правила и добавить файл к исследованию."""
    if not is_extension_allowed(name):
        raise ValueError(f"Формат «{get_extension(name)}» не поддерживается")
    if not is_size_allowed(size_kb):
        raise ValueError("Недопустимый размер файла (максимум 50 МБ)")
    if not is_name_free(files, research_id, name):
        raise ValueError("Файл с таким именем уже есть в исследовании")
    file_id = max((file["id"] for file in files), default=0) + 1
    file = {
        "id": file_id,
        "research_id": research_id,
        "name": name,
        "size_kb": size_kb,
        "uploaded_at": date.today().isoformat(),
    }
    files.append(file)
    return file


def remove_file(files: list[dict], file_id: int) -> bool:
    """Удалить файл из списка по идентификатору."""
    for index, file in enumerate(files):
        if file["id"] == file_id:
            del files[index]
            return True
    return False


def get_research_files(files: list[dict], research_id: int) -> list[dict]:
    """Файлы выбранного исследования."""
    return [file for file in files if file["research_id"] == research_id]


def get_total_size(files: list[dict]) -> int:
    """Суммарный размер файлов в килобайтах."""
    return sum(file["size_kb"] for file in files)


def get_upload_status(is_allowed: bool, is_size_ok: bool) -> str:
    """Итоговый статус загрузки файла (функция из ПР1)."""
    if is_allowed and is_size_ok:
        return "Файл можно загрузить"
    return "Файл не может быть загружен"
