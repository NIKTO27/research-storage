from django.contrib import admin

from .models import ResearchFile


@admin.register(ResearchFile)
class ResearchFileAdmin(admin.ModelAdmin):
    list_display = (
        "name", "research", "extension", "size_kb", "is_large",
        "uploaded_at", "status",
    )
    list_display_links = ("name",)
    list_editable = ("status",)
    list_filter = ("status", "extension", "is_large", "research__category")
    search_fields = ("name", "research__title")
    ordering = ("-uploaded_at", "name")  # сначала новые, затем по имени
    list_per_page = 10  # записей на одной странице списка
    date_hierarchy = "uploaded_at"
    autocomplete_fields = ("research",)
    list_select_related = ("research",)
    readonly_fields = ("extension", "is_large")
    actions = ("make_active", "make_archived", "make_deleted")

    @admin.action(description="Сделать доступными")
    def make_active(self, request, queryset):
        updated = queryset.update(status=ResearchFile.Status.ACTIVE)
        self.message_user(request, f"Доступных файлов: {updated}")

    @admin.action(description="Перенести в архив")
    def make_archived(self, request, queryset):
        updated = queryset.update(status=ResearchFile.Status.ARCHIVED)
        self.message_user(request, f"Перенесено в архив: {updated}")

    @admin.action(description="Пометить удалёнными")
    def make_deleted(self, request, queryset):
        updated = queryset.update(status=ResearchFile.Status.DELETED)
        self.message_user(request, f"Помечено удалёнными: {updated}")
