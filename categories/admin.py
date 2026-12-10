from django.contrib import admin
from django.db.models import Count

from .models import Category


@admin.register(Category)
class CategoryAdmin(admin.ModelAdmin):
    list_display = ("name", "description", "researches_total")
    search_fields = ("name",)
    ordering = ("name",)
    list_per_page = 20

    def get_queryset(self, request):
        return super().get_queryset(request).annotate(
            _researches=Count("researches")
        )

    @admin.display(description="Исследований", ordering="_researches")
    def researches_total(self, obj):
        return obj._researches
