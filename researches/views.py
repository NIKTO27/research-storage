from django.contrib import messages
from django.contrib.auth.mixins import LoginRequiredMixin
from django.contrib.messages.views import SuccessMessageMixin
from django.shortcuts import redirect
from django.db.models import Avg, Count, Max, Q, Sum
from django.views.generic import (
    CreateView, DetailView, ListView, TemplateView, UpdateView,
)

from authors.models import Author
from categories.models import Category
from files.models import ResearchFile
from homepage.utils import text_search
from research_service.utils import DataMixin

from .forms import ResearchFilterForm, ResearchForm
from .models import Research

SORT_FIELDS = {
    "new": "-research_date",
    "old": "research_date",
    "title": "title",
    "files": "-files_count",
    "size": "-files_size",
}


def filter_researches(researches, data):
    """Применить очищенные данные формы фильтрации."""
    researches = text_search(researches, data["q"], "title", "description")
    if data["category"]:
        researches = researches.filter(category=data["category"])
    if data.get("author"):
        researches = researches.filter(author=data["author"])
    if data["date_from"]:
        researches = researches.filter(research_date__gte=data["date_from"])
    if data["date_to"]:
        researches = researches.filter(research_date__lte=data["date_to"])
    if data["has_files"] == "yes":
        researches = researches.filter(files_count__gt=0)
    elif data["has_files"] == "no":
        researches = researches.filter(files_count=0)
    return researches.order_by(
        SORT_FIELDS.get(data["sort"], "-research_date"), "title"
    )


class ResearchListView(DataMixin, ListView):
    """Исследования: форма фильтрации, сортировка, пагинация."""

    template_name = "researches/research_list.html"
    context_object_name = "researches"
    title_page = "Исследования"
    # paginate_by = 6 задаёт примесь DataMixin.

    with_author_filter = True

    def get_base_queryset(self):
        return Research.objects.all()

    def get_queryset(self):
        self.form = ResearchFilterForm(
            self.request.GET or None, with_author=self.with_author_filter
        )
        researches = self.get_base_queryset().with_related().with_file_stats()
        researches = researches.order_by("-research_date", "title")
        if self.form.is_valid():
            researches = filter_researches(
                researches, self.form.cleaned_data
            )
        return researches

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        return self.get_mixin_context(
            context,
            form=self.form,
            researches_total=self.get_base_queryset().count(),
        )


class MyResearchListView(LoginRequiredMixin, ResearchListView):
    """Мои исследования: только записи автора текущего пользователя."""

    title_page = "Мои исследования"
    with_author_filter = False

    def get_base_queryset(self):
        return Research.objects.owned_by(self.request.user)


class ResearchDetailView(DataMixin, DetailView):
    """Карточка исследования (поиск по slug из URL)."""

    template_name = "researches/research_detail.html"
    context_object_name = "research"

    def get_queryset(self):
        return Research.objects.with_related().with_file_stats()

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        research = self.object
        return self.get_mixin_context(
            context,
            title=research.title,
            can_edit=research.is_editable_by(self.request.user),
            files=research.files.order_by("status", "name"),
            same_category=Research.objects.in_category(research.category)
            .exclude(pk=research.pk)[:5],
        )


class ResearchCreateView(
    LoginRequiredMixin, DataMixin, SuccessMessageMixin, CreateView
):
    """Новое исследование: GET — пустая форма, POST — проверка и сохранение.

    Доступно только после входа; автором становится профиль текущего
    пользователя. После сохранения CreateView перенаправляет на
    research.get_absolute_url() (success_url не задан).
    """

    form_class = ResearchForm
    template_name = "researches/research_form.html"
    title_page = "Новое исследование"
    success_message = "Исследование «%(title)s» создано."

    def dispatch(self, request, *args, **kwargs):
        if request.user.is_authenticated and not request.user.author_profile:
            messages.info(
                request,
                "Чтобы добавлять исследования, заполните профиль автора.",
            )
            return redirect("users:profile")
        return super().dispatch(request, *args, **kwargs)

    def get_form_kwargs(self):
        kwargs = super().get_form_kwargs()
        kwargs["author"] = self.request.user.author_profile
        return kwargs

    def form_valid(self, form):
        # Владелец назначается на сервере, а не из данных формы.
        form.instance.author = self.request.user.author_profile
        return super().form_valid(form)


class ResearchUpdateView(
    LoginRequiredMixin, DataMixin, SuccessMessageMixin, UpdateView
):
    """Редактирование: форма заполняется из объекта (instance=self.object).

    Чужое исследование (не модератору) — 404: его нет в get_queryset().
    """

    form_class = ResearchForm
    template_name = "researches/research_form.html"
    context_object_name = "research"
    title_page = "Редактирование исследования"
    success_message = "Изменения сохранены."

    def get_queryset(self):
        return Research.objects.editable_by(self.request.user)

    def get_form_kwargs(self):
        kwargs = super().get_form_kwargs()
        kwargs["author"] = self.object.author
        return kwargs


class StatisticsView(DataMixin, TemplateView):
    """Статистика хранилища средствами ORM."""

    template_name = "researches/statistics.html"
    title_page = "Статистика хранилища"

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        active = Q(status=ResearchFile.Status.ACTIVE)
        category_active = Q(
            researches__files__status=ResearchFile.Status.ACTIVE
        )
        context.update({
            "totals": ResearchFile.objects.aggregate(
                files_total=Count("id"),
                files_active=Count("id", filter=active),
                files_archived=Count(
                    "id", filter=Q(status=ResearchFile.Status.ARCHIVED)
                ),
                files_deleted=Count(
                    "id", filter=Q(status=ResearchFile.Status.DELETED)
                ),
                total_kb=Sum("size_kb", filter=active, default=0),
                largest_kb=Max("size_kb", default=0),
            ),
            "by_category": Category.objects.annotate(
                researches_count=Count("researches", distinct=True),
                files_count=Count(
                    "researches__files", filter=category_active
                ),
                total_kb=Sum(
                    "researches__files__size_kb",
                    filter=category_active,
                    default=0,
                ),
            ).order_by("-researches_count", "name"),
            "by_author": Author.objects.annotate(
                researches_count=Count("researches"),
            ).order_by("-researches_count", "name"),
            "productive": Author.objects.annotate(
                researches_count=Count("researches"),
            ).filter(researches_count__gt=2),
            "by_extension": ResearchFile.objects.active().values("extension")
            .annotate(
                files_count=Count("id"),
                total_kb=Sum("size_kb"),
                avg_kb=Avg("size_kb"),
                large_count=Count("id", filter=Q(is_large=True)),
            ).order_by("-files_count", "extension"),
            "without_files": Research.objects.without_files().only(
                "id", "title", "slug"
            ),
        })
        return context
