from django.db.models import Count
from django.shortcuts import get_object_or_404, render

from .models import Category


def category_list(request):
    categories = Category.objects.annotate(
        researches_count=Count("researches"),
    )
    return render(
        request, "categories/category_list.html", {"categories": categories}
    )


def category_detail(request, category_id):
    category = get_object_or_404(Category, pk=category_id)
    researches = category.researches.select_related("author").order_by(
        "-research_date"
    )
    return render(
        request,
        "categories/category_detail.html",
        {"category": category, "researches": researches},
    )
