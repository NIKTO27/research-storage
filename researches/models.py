from django.db import models
from django.db.models import Count, Q, Sum
from django.urls import reverse
from django.utils.text import slugify
from unidecode import unidecode

from authors.models import Author
from categories.models import Category

ACTIVE_FILES = Q(files__status="active")
MODERATE_PERMISSION = "researches.moderate_research"


def can_manage_all(user):
    """Модератор: право изменять любые исследования и файлы."""
    return user.is_authenticated and user.has_perm(MODERATE_PERMISSION)


def make_slug(title, pk):
    """«Рост бактерий», 5 -> rost-bakterii-5."""
    base = slugify(unidecode(title))[:200] or "research"
    return f"{base}-{pk}"


class ResearchQuerySet(models.QuerySet):
    """Типовые выборки исследований."""

    def with_related(self):
        return self.select_related("category", "author")

    def with_file_stats(self):
        """Число и объём доступных файлов каждого исследования."""
        return self.annotate(
            files_count=Count("files", filter=ACTIVE_FILES),
            files_size=Sum("files__size_kb", filter=ACTIVE_FILES, default=0),
        )

    def without_files(self):
        return self.exclude(files__status="active")

    def in_category(self, category):
        return self.filter(category=category)

    def owned_by(self, user):
        """Исследования автора, связанного с учётной записью user."""
        if not user.is_authenticated:
            return self.none()
        return self.filter(author__user=user)

    def editable_by(self, user):
        """Что пользователь может изменять: свои или все (модератор)."""
        return self if can_manage_all(user) else self.owned_by(user)


class Research(models.Model):
    """Научное исследование, к которому прикладываются файлы."""

    title = models.CharField(max_length=255, verbose_name="Название")
    slug = models.SlugField(
        max_length=255,
        unique=True,
        blank=True,
        editable=False,
        verbose_name="Адрес (slug)",
    )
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

    objects = ResearchQuerySet.as_manager()

    class Meta:
        ordering = ["-research_date", "title"]
        verbose_name = "Исследование"
        verbose_name_plural = "Исследования"
        # Пользовательское разрешение (ПР14): выдаётся группе модераторов.
        permissions = [
            ("moderate_research",
             "Может изменять любые исследования и их файлы"),
        ]

    def __str__(self):
        return self.title

    def is_editable_by(self, user):
        """Владелец (автор) или модератор."""
        return can_manage_all(user) or (
            user.is_authenticated and self.author.user_id == user.pk
        )

    def save(self, *args, **kwargs):
        """После первого сохранения сформировать slug с id исследования."""
        super().save(*args, **kwargs)
        if not self.slug:
            self.slug = make_slug(self.title, self.pk)
            super().save(update_fields=["slug"])

    def get_absolute_url(self):
        return reverse("researches:detail", args=[self.slug])
