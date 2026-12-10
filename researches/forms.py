from django import forms
from django.db.models.functions import Lower
from django.utils import timezone

from authors.models import Author
from categories.models import Category

from .models import Research

SORT_CHOICES = [
    ("new", "Сначала новые"),
    ("old", "Сначала старые"),
    ("title", "По названию"),
    ("files", "По количеству файлов"),
    ("size", "По объёму файлов"),
]
HAS_FILES_CHOICES = [
    ("", "Не важно"),
    ("yes", "Есть файлы"),
    ("no", "Без файлов"),
]


class BootstrapMixin:
    """Добавить полям формы классы Bootstrap."""

    def apply_bootstrap(self):
        for field in self.fields.values():
            widget = field.widget
            if isinstance(widget, forms.Select):
                widget.attrs.setdefault("class", "form-select")
            elif isinstance(widget, forms.CheckboxInput):
                widget.attrs.setdefault("class", "form-check-input")
            else:
                widget.attrs.setdefault("class", "form-control")


class ResearchFilterForm(BootstrapMixin, forms.Form):
    """Фильтрация списка исследований (GET-параметры).

    with_author=False — для «Моих исследований»: фильтр по автору не нужен.
    """

    q = forms.CharField(
        label="Поиск", required=False, max_length=100,
        widget=forms.TextInput(attrs={"placeholder": "Название или описание"}),
    )
    category = forms.ModelChoiceField(
        label="Категория", required=False,
        queryset=Category.objects.all(), empty_label="Все",
    )
    author = forms.ModelChoiceField(
        label="Автор", required=False,
        queryset=Author.objects.all(), empty_label="Все",
    )
    has_files = forms.ChoiceField(
        label="Файлы", required=False, choices=HAS_FILES_CHOICES,
    )
    date_from = forms.DateField(
        label="С даты", required=False,
        widget=forms.DateInput(attrs={"type": "date"}),
    )
    date_to = forms.DateField(
        label="По дату", required=False,
        widget=forms.DateInput(attrs={"type": "date"}),
    )
    sort = forms.ChoiceField(
        label="Сортировка", required=False, choices=SORT_CHOICES,
    )

    def __init__(self, *args, with_author=True, **kwargs):
        super().__init__(*args, **kwargs)
        if not with_author:
            del self.fields["author"]
        self.apply_bootstrap()

    def clean_q(self):
        return self.cleaned_data["q"].strip()

    def clean(self):
        cleaned_data = super().clean()
        date_from = cleaned_data.get("date_from")
        date_to = cleaned_data.get("date_to")
        if date_from and date_to and date_from > date_to:
            raise forms.ValidationError(
                "Начальная дата периода не может быть позже конечной."
            )
        return cleaned_data


class ResearchForm(BootstrapMixin, forms.ModelForm):
    """Создание и редактирование исследования."""

    class Meta:
        model = Research
        # author в форме нет: его назначает представление (ПР14).
        fields = ("title", "description", "category", "research_date")
        labels = {"research_date": "Дата проведения исследования"}
        help_texts = {
            "title": "Название должно быть уникальным среди работ автора.",
        }
        widgets = {
            "description": forms.Textarea(attrs={"rows": 4}),
            "research_date": forms.DateInput(
                attrs={"type": "date"}, format="%Y-%m-%d"
            ),
        }

    def __init__(self, *args, author, **kwargs):
        super().__init__(*args, **kwargs)
        # Автор нужен для проверки уникальности названия в clean().
        self.author = author
        self.apply_bootstrap()

    def clean_title(self):
        title = " ".join(self.cleaned_data["title"].split())
        if len(title) < 5:
            raise forms.ValidationError("Название слишком короткое.")
        return title

    def clean_research_date(self):
        research_date = self.cleaned_data["research_date"]
        if research_date > timezone.localdate():
            raise forms.ValidationError(
                "Дата исследования не может быть в будущем."
            )
        return research_date

    def clean(self):
        """У автора не может быть двух исследований с одним названием."""
        cleaned_data = super().clean()
        title = cleaned_data.get("title")
        author = self.author
        if title:
            # iexact в SQLite не работает с кириллицей, поэтому Lower()
            duplicates = Research.objects.annotate(
                title_lower=Lower("title")
            ).filter(author=author, title_lower=title.lower())
            if self.instance.pk:
                duplicates = duplicates.exclude(pk=self.instance.pk)
            if duplicates.exists():
                raise forms.ValidationError(
                    f"У автора «{author}» уже есть исследование "
                    f"«{title}»."
                )
        return cleaned_data
