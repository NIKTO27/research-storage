"""Класс ResearchFile (файл результата) и функции работы с файлами."""
from datetime import date
from typing import List, Optional

from .researches import Research

ALLOWED_EXTENSIONS = {
    "pdf", "docx", "xlsx", "csv", "txt", "zip", "py", "ipynb", "png", "jpg",
}
MAX_FILE_SIZE_KB = 51200  # 50 МБ
LARGE_FILE_KB = 10240  # файлы от 10 МБ считаются большими


class ResearchFile:
    """Файл с результатами, приложенный к исследованию."""

    def __init__(
        self,
        file_id: int,
        research: Research,
        name: str,
        size_kb: int,
        uploaded_at: str,
        is_deleted: bool = False,
    ) -> None:
        if not ResearchFile.validate_extension(name):
            raise ValueError("Формат файла не поддерживается")
        if not ResearchFile.validate_size(size_kb):
            raise ValueError("Недопустимый размер файла (максимум 50 МБ)")
        self.id = file_id
        self.research = research
        self.name = name
        self.size_kb = size_kb
        self.uploaded_at = uploaded_at
        self.is_deleted = is_deleted

    @staticmethod
    def get_extension(name: str) -> str:
        return name.rsplit(".", 1)[1].lower() if "." in name else ""

    @staticmethod
    def validate_extension(name: str) -> bool:
        return ResearchFile.get_extension(name) in ALLOWED_EXTENSIONS

    @staticmethod
    def validate_size(size_kb: int) -> bool:
        return 0 < size_kb <= MAX_FILE_SIZE_KB

    @property
    def extension(self) -> str:
        return ResearchFile.get_extension(self.name)

    @property
    def size_bytes(self) -> int:
        """Размер в байтах (для фильтра шаблонов filesizeformat)."""
        return self.size_kb * 1024

    @property
    def uploaded_value(self) -> date:
        """Дата загрузки как объект date."""
        return date.fromisoformat(self.uploaded_at)

    @property
    def size_mb(self) -> float:
        return round(self.size_kb / 1024, 2)

    def is_large(self) -> bool:
        return self.size_kb >= LARGE_FILE_KB

    def delete(self) -> None:
        """Пометить файл удалённым (запись остаётся в истории)."""
        self.is_deleted = True

    def restore(self) -> None:
        """Восстановить удалённый файл."""
        self.is_deleted = False

    def to_data(self) -> dict:
        return {
            "id": self.id,
            "research_id": self.research.id,
            "name": self.name,
            "size_kb": self.size_kb,
            "uploaded_at": self.uploaded_at,
            "is_deleted": self.is_deleted,
        }

    def __str__(self) -> str:
        state = " (удалён)" if self.is_deleted else ""
        return f"#{self.id}: {self.name}, {self.size_kb} КБ{state}"


def get_research_files(
    files: List[ResearchFile],
    research: Research,
    include_deleted: bool = False,
) -> List[ResearchFile]:
    """Файлы исследования (по умолчанию без удалённых)."""
    return [
        f for f in files
        if f.research is research and (include_deleted or not f.is_deleted)
    ]


def is_name_free(
    files: List[ResearchFile], research: Research, name: str
) -> bool:
    """Имя не занято среди действующих файлов исследования."""
    return not any(
        f.name.lower() == name.lower()
        for f in get_research_files(files, research)
    )


def add_file(
    files: List[ResearchFile],
    research: Research,
    name: str,
    size_kb: int,
) -> Optional[ResearchFile]:
    """Добавить файл; вернуть None, если имя уже занято.

    Неверный формат или размер вызывает ValueError (в конструкторе).
    """
    if not is_name_free(files, research, name):
        return None
    new_id = max((f.id for f in files), default=0) + 1
    file = ResearchFile(
        new_id, research, name, size_kb, date.today().isoformat()
    )
    files.append(file)
    return file


def find_file_by_id(
    files: List[ResearchFile], file_id: int
) -> Optional[ResearchFile]:
    """Найти файл по идентификатору."""
    return next((f for f in files if f.id == file_id), None)


def delete_file(files: List[ResearchFile], file_id: int) -> bool:
    """Найти действующий файл и пометить удалённым методом delete()."""
    file = find_file_by_id(files, file_id)
    if file is None or file.is_deleted:
        return False
    file.delete()
    return True


def get_total_size(files: List[ResearchFile]) -> int:
    """Суммарный размер файлов в килобайтах."""
    return sum(f.size_kb for f in files)


def get_upload_status(is_allowed: bool, is_size_ok: bool) -> str:
    """Итоговый статус загрузки файла (функция из ПР1)."""
    if is_allowed and is_size_ok:
        return "Файл можно загрузить"
    return "Файл не может быть загружен"
