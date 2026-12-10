from django import forms
from django.contrib.auth.forms import (
    AuthenticationForm, PasswordChangeForm, PasswordResetForm, SetPasswordForm,
    UserCreationForm,
)
from django.db import transaction

from authors.models import Author
from researches.forms import BootstrapMixin

from .models import User


def check_email_free(email, user=None):
    """E-mail не занят другим пользователем или другим автором."""
    users = User.objects.filter(email__iexact=email)
    authors = Author.objects.filter(email__iexact=email)
    if user is not None and user.pk:
        users = users.exclude(pk=user.pk)
        authors = authors.exclude(user=user)
    if users.exists():
        raise forms.ValidationError(
            "Пользователь с таким e-mail уже зарегистрирован."
        )
    if authors.exists():
        raise forms.ValidationError(
            "Этот e-mail указан у автора без учётной записи. Чтобы получить "
            "доступ к его исследованиям, обратитесь к администратору."
        )
    return email.lower()


class LoginForm(BootstrapMixin, AuthenticationForm):
    """Форма входа: проверку логина и пароля выполняет AuthenticationForm."""

    error_messages = {
        **AuthenticationForm.error_messages,
        "invalid_login": "Неверное имя пользователя или пароль.",
    }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields["username"].label = "Логин"
        self.fields["password"].label = "Пароль"
        self.apply_bootstrap()


class CustomUserCreationForm(BootstrapMixin, UserCreationForm):
    """Регистрация: учётная запись + профиль автора исследований."""

    name = forms.CharField(
        label="Имя для отображения", max_length=150,
        help_text="Так вас увидят другие: «Иван Петров».",
    )
    email = forms.EmailField(
        label="Электронная почта",
        help_text="Нужна для восстановления пароля.",
    )
    organization = forms.CharField(
        label="Организация", max_length=200, required=False,
    )

    class Meta:
        model = User
        fields = ("username", "name", "email")
        labels = {"username": "Логин"}

    field_order = [
        "username", "name", "email", "organization",
        "password1", "password2",
    ]

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.apply_bootstrap()

    def clean_name(self):
        name = " ".join(self.cleaned_data["name"].split())
        if len(name) < 2:
            raise forms.ValidationError("Имя слишком короткое.")
        return name

    def clean_email(self):
        return check_email_free(self.cleaned_data["email"])

    @transaction.atomic
    def save(self, commit=True):
        user = super().save(commit=commit)
        if commit:
            Author.objects.create(
                user=user,
                name=user.name,
                email=user.email,
                organization=self.cleaned_data["organization"],
            )
        return user


class UserProfileForm(BootstrapMixin, forms.ModelForm):
    """Профиль: имя, e-mail и организация. Логин изменить нельзя."""

    organization = forms.CharField(
        label="Организация", max_length=200, required=False,
    )

    class Meta:
        model = User
        fields = ("name", "email")
        labels = {
            "name": "Имя для отображения",
            "email": "Электронная почта",
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields["name"].required = True
        self.fields["email"].required = True
        author = self.instance.author_profile
        if author:
            self.fields["organization"].initial = author.organization
        self.apply_bootstrap()

    def clean_email(self):
        return check_email_free(self.cleaned_data["email"], self.instance)

    @transaction.atomic
    def save(self, commit=True):
        user = super().save(commit=commit)
        # Профиль автора создаётся при первом сохранении (например, у
        # суперпользователя) и дальше обновляется вместе с учётной записью.
        author = user.author_profile or Author(user=user)
        author.name = user.name
        author.email = user.email
        author.organization = self.cleaned_data["organization"]
        if commit:
            author.save()
        return user


class StyledPasswordChangeForm(BootstrapMixin, PasswordChangeForm):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.apply_bootstrap()


class StyledPasswordResetForm(BootstrapMixin, PasswordResetForm):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.apply_bootstrap()


class StyledSetPasswordForm(BootstrapMixin, SetPasswordForm):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.apply_bootstrap()
