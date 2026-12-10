from django.contrib.auth.mixins import LoginRequiredMixin
from django.contrib.messages.views import SuccessMessageMixin
from django.urls import reverse_lazy
from django.views.generic import CreateView, TemplateView, UpdateView

from research_service.utils import DataMixin

from .forms import CustomUserCreationForm, UserProfileForm


class RegisterView(DataMixin, CreateView):
    """Регистрация: GET — пустая форма, POST — проверка и создание."""

    form_class = CustomUserCreationForm
    template_name = "registration/register.html"
    success_url = reverse_lazy("users:register_done")
    title_page = "Регистрация"


class RegisterDoneView(DataMixin, TemplateView):
    """Страница успешной регистрации."""

    template_name = "registration/register_done.html"
    title_page = "Регистрация завершена"


class ProfileUpdateView(
    LoginRequiredMixin, DataMixin, SuccessMessageMixin, UpdateView
):
    """Профиль текущего пользователя (чужой открыть нельзя: id в URL нет)."""

    form_class = UserProfileForm
    template_name = "registration/profile.html"
    success_url = reverse_lazy("users:profile")
    success_message = "Профиль сохранён."
    title_page = "Профиль"

    def get_object(self, queryset=None):
        return self.request.user
