from django.contrib.auth import views as auth_views
from django.urls import path, reverse_lazy

from . import views
from .forms import (
    LoginForm, StyledPasswordChangeForm, StyledPasswordResetForm,
    StyledSetPasswordForm,
)

app_name = "users"

urlpatterns = [
    path(
        "login/",
        auth_views.LoginView.as_view(
            form_class=LoginForm, extra_context={"title": "Вход"},
        ),
        name="login",
    ),
    # Выход только POST-запросом (форма с csrf_token в навигации).
    path("logout/", auth_views.LogoutView.as_view(), name="logout"),
    path("register/", views.RegisterView.as_view(), name="register"),
    path(
        "register/done/", views.RegisterDoneView.as_view(),
        name="register_done",
    ),
    path("profile/", views.ProfileUpdateView.as_view(), name="profile"),
    # Смена пароля (пользователь вошёл и знает старый пароль).
    path(
        "password-change/",
        auth_views.PasswordChangeView.as_view(
            form_class=StyledPasswordChangeForm,
            success_url=reverse_lazy("users:password_change_done"),
            extra_context={"title": "Смена пароля"},
        ),
        name="password_change",
    ),
    path(
        "password-change/done/",
        auth_views.PasswordChangeDoneView.as_view(
            extra_context={"title": "Пароль изменён"},
        ),
        name="password_change_done",
    ),
    # Восстановление забытого пароля по ссылке из письма.
    path(
        "password-reset/",
        auth_views.PasswordResetView.as_view(
            form_class=StyledPasswordResetForm,
            success_url=reverse_lazy("users:password_reset_done"),
            extra_context={"title": "Восстановление пароля"},
        ),
        name="password_reset",
    ),
    path(
        "password-reset/done/",
        auth_views.PasswordResetDoneView.as_view(
            extra_context={"title": "Письмо отправлено"},
        ),
        name="password_reset_done",
    ),
    path(
        "reset/<uidb64>/<token>/",
        auth_views.PasswordResetConfirmView.as_view(
            form_class=StyledSetPasswordForm,
            success_url=reverse_lazy("users:password_reset_complete"),
            extra_context={"title": "Новый пароль"},
        ),
        name="password_reset_confirm",
    ),
    path(
        "reset/done/",
        auth_views.PasswordResetCompleteView.as_view(
            extra_context={"title": "Пароль восстановлен"},
        ),
        name="password_reset_complete",
    ),
]
