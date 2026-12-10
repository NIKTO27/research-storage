from django.db.models import Sum
from django.shortcuts import render
from django.views.generic import TemplateView

from authors.models import Author
from files.models import ResearchFile
from researches.models import Research


class HomePageView(TemplateView):
    """Главная страница: шаблон + сводные показатели хранилища."""

    template_name = "homepage/index.html"

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        active_files = ResearchFile.objects.active()
        total = active_files.aggregate(total=Sum("size_kb", default=0))
        context.update({
            "researches_count": Research.objects.count(),
            "files_count": active_files.count(),
            "total_size_bytes": total["total"] * 1024,
            "authors_count": Author.objects.count(),
            "latest_files": active_files.with_related()
            .order_by("-uploaded_at")[:5],
        })
        return context


def page_not_found(request, exception):
    return render(request, "404.html", status=404)
