from django.apps import AppConfig


class UsersConfig(AppConfig):
    # AutoField — как у исходной таблицы auth_user.
    default_auto_field = "django.db.models.AutoField"
    name = "users"
    verbose_name = "Пользователи"
