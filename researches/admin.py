from django.contrib import admin

from files.models import ResearchFile

from .models import Research

admin.site.site_header = "Хранилище исследований — администрирование"
admin.site.site_title = "Хранилище исследований"
admin.site.index_title = "Управление данными хранилища"
admin.site.empty_value_display = "—"


class ResearchFileInline(admin.TabularInline):
    """Файлы исследования прямо на странице исследования."""

    model = ResearchFile
    extra = 0
    fields = ("name", "size_kb", "uploaded_at", "status", "is_large")
    readonly_fields = ("is_large",)
    show_change_link = True


@admin.register(Research)
class ResearchAdmin(admin.ModelAdmin):
    list_display = (
        "title", "category", "author", "research_date", "files_total",
    )
    list_filter = ("category", "author", "research_date")
    search_fields = ("title", "description", "author__name")
    ordering = ("-research_date", "title")  # сначала новые, затем по названию
    list_per_page = 10  # записей на одной странице списка
    date_hierarchy = "research_date"
    autocomplete_fields = ("category", "author")
    list_select_related = ("category", "author")
    readonly_fields = ("slug",)
    inlines = (ResearchFileInline,)
    fieldsets = (
        (None, {"fields": ("title", "description")}),
        ("Связи", {"fields": ("category", "author", "research_date")}),
        ("Служебное", {"fields": ("slug",)}),
    )

    def get_queryset(self, request):
        return super().get_queryset(request).with_file_stats()

    @admin.display(description="Доступных файлов", ordering="files_count")
    def files_total(self, obj):
        return obj.files_count
