from django.db import models


class Category(models.Model):
    """Категория (область науки) исследований."""

    name = models.CharField(
        max_length=100, unique=True, verbose_name="Название категории",
    )
    description = models.TextField(blank=True, verbose_name="Описание")

    class Meta:
        ordering = ["name"]
        verbose_name = "Категория"
        verbose_name_plural = "Категории"

    def __str__(self):
        return self.name
