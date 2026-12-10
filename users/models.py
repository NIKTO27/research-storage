from django.contrib.auth.models import AbstractUser
from django.db import models


class User(AbstractUser):
    """Учётная запись сервиса (пользовательская модель Django).

    username, password, email, is_staff, группы и разрешения наследуются
    от AbstractUser. Связь с автором исследований — поле Author.user
    (обратное имя user.author).
    """

    name = models.CharField(
        max_length=150, blank=True, verbose_name="Имя для отображения",
    )

    # Дополнительные поля, которые запрашивает createsuperuser.
    REQUIRED_FIELDS = ["email", "name"]

    class Meta:
        # Модель подключена к существующей таблице auth_user, поэтому
        # переход на AUTH_USER_MODEL не потребовал пересоздания базы.
        db_table = "auth_user"
        verbose_name = "Пользователь"
        verbose_name_plural = "Пользователи"

    def __str__(self):
        return self.name or self.username

    @property
    def author_profile(self):
        """Автор, связанный с учётной записью, или None."""
        return getattr(self, "author", None)
