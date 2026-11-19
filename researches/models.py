from django.db import models

from authors.models import Author
from categories.models import Category


class Research(models.Model):
    """Научное исследование, к которому прикладываются файлы."""

    title = models.CharField(max_length=255, verbose_name="Название")
    description = models.TextField(blank=True, verbose_name="Описание")
    category = models.ForeignKey(
        Category,
        on_delete=models.PROTECT,
        related_name="researches",
        verbose_name="Категория",
    )
    author = models.ForeignKey(
        Author,
        on_delete=models.PROTECT,
        related_name="researches",
        verbose_name="Автор",
    )
    research_date = models.DateField(verbose_name="Дата проведения")

    class Meta:
        ordering = ["-research_date", "title"]
        verbose_name = "Исследование"
        verbose_name_plural = "Исследования"

    def __str__(self):
        return self.title
