from django.contrib import admin
from django.db.models import Count

from researches.models import Research

from .models import Author


class AuthorResearchInline(admin.TabularInline):
    model = Research
    extra = 0
    fields = ("title", "category", "research_date")
    show_change_link = True


@admin.register(Author)
class AuthorAdmin(admin.ModelAdmin):
    list_display = ("name", "email", "organization", "researches_total")
    list_editable = ("organization",)
    search_fields = ("name", "email", "organization")
    ordering = ("name",)
    list_per_page = 20
    inlines = (AuthorResearchInline,)

    def get_queryset(self, request):
        return super().get_queryset(request).annotate(
            _researches=Count("researches")
        )

    @admin.display(description="Исследований", ordering="_researches")
    def researches_total(self, obj):
        return obj._researches
