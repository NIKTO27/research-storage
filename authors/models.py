from django.conf import settings
from django.db import models


class Author(models.Model):
    """Автор исследований."""

    name = models.CharField(max_length=200, verbose_name="Имя автора")
    email = models.EmailField(unique=True, verbose_name="Электронная почта")
    organization = models.CharField(
        max_length=200, blank=True, verbose_name="Организация",
    )
    # Учётная запись автора (ПР14). У авторов из исходных данных её нет,
    # администратор может привязать её в админ-зоне.
    user = models.OneToOneField(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="author",
        verbose_name="Учётная запись",
    )

    class Meta:
        ordering = ["name"]
        verbose_name = "Автор"
        verbose_name_plural = "Авторы"

    def __str__(self):
        return self.name
