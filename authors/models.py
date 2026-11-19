from django.db import models


class Author(models.Model):
    """Автор исследований."""

    name = models.CharField(max_length=200, verbose_name="Имя автора")
    email = models.EmailField(unique=True, verbose_name="Электронная почта")
    organization = models.CharField(
        max_length=200, blank=True, verbose_name="Организация",
    )

    class Meta:
        ordering = ["name"]
        verbose_name = "Автор"
        verbose_name_plural = "Авторы"

    def __str__(self):
        return self.name
