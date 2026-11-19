from django.core.validators import MaxValueValidator, MinValueValidator
from django.db import models
from django.db.models import Case, Value, When
from django.db.models.functions import Lower
from django.urls import reverse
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


class FileQuerySet(models.QuerySet):
    """Типовые выборки файлов."""

    def with_related(self):
        return self.select_related(
            "research", "research__author", "research__category"
        )

    def active(self):
        return self.filter(status=ResearchFile.Status.ACTIVE)

    def archived(self):
        return self.filter(status=ResearchFile.Status.ARCHIVED)

    def deleted(self):
        return self.filter(status=ResearchFile.Status.DELETED)

    def stored(self):
        """Файлы, которые хранятся (доступные и архивные)."""
        return self.exclude(status=ResearchFile.Status.DELETED)

    def of_type(self, extension):
        return self.filter(extension=extension.lower())

    def name_taken(self, research, name, exclude_pk=None):
        """Занято ли имя среди хранимых файлов исследования."""
        # iexact в SQLite не работает с кириллицей, поэтому Lower()
        queryset = self.stored().annotate(name_lower=Lower("name")).filter(
            research=research, name_lower=name.lower()
        )
        if exclude_pk:
            queryset = queryset.exclude(pk=exclude_pk)
        return queryset.exists()


class ResearchFile(models.Model):
    """Файл с результатами, приложенный к исследованию."""

    class Status(models.TextChoices):
        ACTIVE = "active", "Доступен"
        ARCHIVED = "archived", "В архиве"
        DELETED = "deleted", "Удалён"

    research = models.ForeignKey(
        Research,
        on_delete=models.CASCADE,
        related_name="files",
        verbose_name="Исследование",
    )
    name = models.CharField(max_length=255, verbose_name="Имя файла")
    file = models.FileField(
        upload_to="research_files/%Y/%m/",
        blank=True,
        verbose_name="Файл",
    )
    extension = models.CharField(
        max_length=10, db_index=True, editable=False, verbose_name="Формат",
    )
    size_kb = models.PositiveIntegerField(
        validators=[MinValueValidator(1), MaxValueValidator(MAX_FILE_SIZE_KB)],
        verbose_name="Размер, КБ",
    )
    is_large = models.GeneratedField(
        expression=Case(
            When(size_kb__gte=LARGE_FILE_KB, then=Value(True)),
            default=Value(False),
            output_field=models.BooleanField(),
        ),
        output_field=models.BooleanField(),
        db_persist=True,
        verbose_name="Большой файл",
    )
    uploaded_at = models.DateField(
        default=timezone.localdate, verbose_name="Дата загрузки",
    )
    status = models.CharField(
        max_length=10,
        choices=Status.choices,
        default=Status.ACTIVE,
        db_index=True,
        verbose_name="Статус файла",
    )

    objects = FileQuerySet.as_manager()

    class Meta:
        ordering = ["-uploaded_at", "name"]
        verbose_name = "Файл"
        verbose_name_plural = "Файлы"

    def __str__(self):
        return self.name

    def save(self, *args, **kwargs):
        """Формат всегда определяется по имени файла."""
        self.extension = get_extension(self.name)
        update_fields = kwargs.get("update_fields")
        if update_fields is not None and "name" in update_fields:
            kwargs["update_fields"] = {*update_fields, "extension"}
        super().save(*args, **kwargs)

    def get_absolute_url(self):
        return reverse("files:detail", args=[self.pk])

    @property
    def size_bytes(self):
        return self.size_kb * 1024

    @property
    def is_active(self):
        return self.status == self.Status.ACTIVE

    def _set_status(self, status):
        self.status = status
        self.save(update_fields=["status"])

    def archive(self):
        """Перенести файл в архив (хранится, но не используется)."""
        self._set_status(self.Status.ARCHIVED)

    def mark_deleted(self):
        """Пометить файл удалённым, не удаляя запись."""
        self._set_status(self.Status.DELETED)

    def restore(self):
        """Вернуть файл в доступные."""
        self._set_status(self.Status.ACTIVE)
