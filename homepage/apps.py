from django.apps import AppConfig
from django.db.backends.signals import connection_created


def register_sqlite_functions(sender, connection, **kwargs):
    """Заменить LOWER в SQLite на Unicode-версию Python.

    Встроенная функция SQLite LOWER() и оператор LIKE понижают регистр
    только у латиницы: без этого поиск «опрос» не находит «Опрос».
    """
    if connection.vendor == "sqlite":
        connection.connection.create_function(
            "LOWER", 1, lambda value: value.lower() if value else value,
            deterministic=True,
        )


class HomepageConfig(AppConfig):
    default_auto_field = "django.db.models.BigAutoField"
    name = "homepage"

    def ready(self):
        connection_created.connect(register_sqlite_functions)
