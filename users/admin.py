from django.contrib import admin
from django.contrib.auth.admin import UserAdmin

from authors.models import Author

from .models import User


class AuthorInline(admin.StackedInline):
    """Профиль автора, связанный с учётной записью."""

    model = Author
    extra = 0
    max_num = 1
    fields = ("name", "email", "organization")
    show_change_link = True


@admin.register(User)
class CustomUserAdmin(UserAdmin):
    list_display = (
        "id", "username", "name", "email", "author", "is_staff", "is_active",
    )
    list_display_links = ("id", "username")
    list_filter = UserAdmin.list_filter + ("groups",)
    list_select_related = ("author",)
    search_fields = ("username", "name", "email")
    ordering = ("username",)
    list_per_page = 20
    inlines = (AuthorInline,)

    fieldsets = UserAdmin.fieldsets + (
        ("Дополнительная информация", {"fields": ("name",)}),
    )
    add_fieldsets = UserAdmin.add_fieldsets + (
        ("Дополнительная информация", {"fields": ("name", "email")}),
    )
