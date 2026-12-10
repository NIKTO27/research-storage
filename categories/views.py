from django.db.models import Count
from django.views.generic import DetailView, ListView

from research_service.utils import DataMixin

from .models import Category


class CategoryListView(DataMixin, ListView):
    """Категории с числом исследований."""

    template_name = "categories/category_list.html"
    context_object_name = "categories"
    title_page = "Категории"
    paginate_by = 10

    def get_queryset(self):
        return Category.objects.annotate(
            researches_count=Count("researches"),
        ).order_by("name")


class CategoryDetailView(DataMixin, DetailView):
    """Категория и её исследования."""

    model = Category
    template_name = "categories/category_detail.html"
    context_object_name = "category"
    pk_url_kwarg = "category_id"

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        return self.get_mixin_context(
            context,
            title=self.object.name,
            researches=self.object.researches.select_related("author")
            .order_by("-research_date"),
        )
