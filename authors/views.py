from django.db.models import Count, Prefetch, Q, Sum
from django.views.generic import DetailView, ListView

from homepage.utils import text_search
from research_service.utils import DataMixin
from researches.models import Research

from .models import Author

ACTIVE = Q(researches__files__status="active")


class AuthorListView(DataMixin, ListView):
    """Авторы с числом исследований и файлов, поиск по q."""

    template_name = "authors/author_list.html"
    context_object_name = "authors"
    title_page = "Авторы"
    paginate_by = 10

    def get_queryset(self):
        authors = Author.objects.annotate(
            researches_count=Count("researches", distinct=True),
            files_count=Count("researches__files", filter=ACTIVE),
        ).order_by("name")
        return text_search(
            authors, self.request.GET.get("q"), "name", "email",
            "organization",
        )

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        return self.get_mixin_context(
            context, query=self.request.GET.get("q", "")
        )


class AuthorDetailView(DataMixin, DetailView):
    """Карточка автора с его исследованиями."""

    template_name = "authors/author_detail.html"
    context_object_name = "author"
    pk_url_kwarg = "author_id"

    def get_queryset(self):
        return Author.objects.prefetch_related(
            Prefetch(
                "researches",
                queryset=Research.objects.select_related("category")
                .with_file_stats(),
            )
        ).annotate(
            total_kb=Sum("researches__files__size_kb", filter=ACTIVE,
                         default=0),
        )

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        return self.get_mixin_context(context, title=self.object.name)
