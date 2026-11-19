from django.core.validators import MaxValueValidator, MinValueValidator
from django.db import models
from django.utils import timezone

from researches.models import Research

ALLOWED_EXTENSIONS = [
    "pdf", "docx", "xlsx", "csv", "txt", "zip", "py", "ipynb", "png", "jpg",
]
MAX_FILE_SIZE_KB = 51200  # 50 МБ
LARGE_FILE_KB = 10240  # от 10 МБ файл считается большим


def get_extension(name):
    """Расширение файла в нижнем регистре."""
    return name.rsplit(".", 1)[1].lower() if "." in name else ""


class ResearchFile(models.Model):
    """Файл с результатами, приложенный к исследованию."""

    research = models.ForeignKey(
        Research,
        on_delete=models.CASCADE,
        related_name="files",
        verbose_name="Исследование",
    )
    name = models.CharField(max_length=255, verbose_name="Имя файла")
    extension = models.CharField(
        max_length=10, db_index=True, editable=False, verbose_name="Формат",
    )
    size_kb = models.PositiveIntegerField(
        validators=[MinValueValidator(1), MaxValueValidator(MAX_FILE_SIZE_KB)],
        verbose_name="Размер, КБ",
    )
    uploaded_at = models.DateField(
        default=timezone.localdate, verbose_name="Дата загрузки",
    )
    is_deleted = models.BooleanField(default=False, verbose_name="Удалён")

    class Meta:
        ordering = ["-uploaded_at", "name"]
        verbose_name = "Файл"
        verbose_name_plural = "Файлы"

    def __str__(self):
        return self.name

    def save(self, *args, **kwargs):
        """Формат всегда определяется по имени файла."""
        self.extension = get_extension(self.name)
        super().save(*args, **kwargs)

    @property
    def size_bytes(self):
        return self.size_kb * 1024

    @property
    def is_large(self):
        return self.size_kb >= LARGE_FILE_KB

    def mark_deleted(self):
        """Пометить файл удалённым, не удаляя запись."""
        self.is_deleted = True
        self.save(update_fields=["is_deleted"])

    def restore(self):
        self.is_deleted = False
        self.save(update_fields=["is_deleted"])
