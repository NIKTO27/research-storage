from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.contrib.auth.mixins import LoginRequiredMixin
from django.shortcuts import get_object_or_404, redirect
from django.utils.http import url_has_allowed_host_and_scheme
from django.views.decorators.http import require_POST
from django.views.generic import CreateView, DetailView, ListView, TemplateView

from categories.models import Category
from homepage.utils import parse_int, text_search
from research_service.utils import DataMixin
from researches.models import Research

from .forms import FileStatusForm, FileUploadForm
from .models import MAX_FILE_SIZE_KB, ResearchFile

SORT_OPTIONS = {
    "new": ("-uploaded_at", "Сначала новые"),
    "name": ("name", "По имени"),
    "-size": ("-size_kb", "Сначала большие"),
    "size": ("size_kb", "Сначала маленькие"),
}


def extensions():
    return ResearchFile.objects.order_by("extension").values_list(
        "extension", flat=True
    ).distinct()


class FileListView(DataMixin, ListView):
    """Файлы: поиск, фильтры, сортировка, пагинация."""

    template_name = "files/file_list.html"
    context_object_name = "files"
    title_page = "Файлы результатов"
    paginate_by = 8

    def get_queryset(self):
        params = self.request.GET
        files = ResearchFile.objects.with_related()
        files = text_search(files, params.get("q"), "name", "research__title")
        extension = params.get("ext", "")
        if extension:
            files = files.of_type(extension)
        self.status = params.get("status", ResearchFile.Status.ACTIVE)
        if self.status in ResearchFile.Status.values:
            files = files.filter(status=self.status)
        category_id = parse_int(params.get("category"))
        if category_id:
            files = files.filter(research__category_id=category_id)
        if params.get("large") == "1":
            files = files.filter(is_large=True)
        sort = params.get("sort", "new")
        if sort not in SORT_OPTIONS:
            sort = "new"
        return files.order_by(SORT_OPTIONS[sort][0], "name")

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        return self.get_mixin_context(
            context,
            extensions=extensions(),
            categories=Category.objects.only("id", "name"),
            statuses=ResearchFile.Status.choices,
            sort_options={k: v[1] for k, v in SORT_OPTIONS.items()},
            filters=self.request.GET,
            status=self.status,
        )


class FileDetailView(DataMixin, DetailView):
    """Карточка файла; номер берётся из параметра URL file_id."""

    template_name = "files/file_detail.html"
    context_object_name = "file"
    pk_url_kwarg = "file_id"

    def get_queryset(self):
        return ResearchFile.objects.with_related()

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        return self.get_mixin_context(context, title=self.object.name)


class FileSearchView(DataMixin, TemplateView):
    """Поиск доступных файлов по формату и диапазону размера."""

    template_name = "files/file_search.html"
    title_page = "Поиск файлов"

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        params = self.request.GET
        extension = params.get("ext", "")
        min_kb = parse_int(params.get("min_kb")) or 0
        max_kb = parse_int(params.get("max_kb")) or MAX_FILE_SIZE_KB
        files = ResearchFile.objects.none()
        if extension:
            files = ResearchFile.objects.with_related().active().of_type(
                extension
            ).filter(size_kb__range=(min_kb, max_kb)).order_by("-size_kb")
        return self.get_mixin_context(
            context,
            extensions=extensions(),
            extension=extension,
            min_kb=min_kb,
            max_kb=max_kb,
            files=files,
        )


class FileUploadView(LoginRequiredMixin, DataMixin, CreateView):
    """Загрузка файла к своему исследованию (модератор — к любому)."""

    form_class = FileUploadForm
    template_name = "files/file_upload.html"
    title_page = "Загрузка файла"

    def dispatch(self, request, *args, **kwargs):
        if not request.user.is_authenticated:
            return self.handle_no_permission()
        self.research = get_object_or_404(
            Research.objects.editable_by(request.user), slug=kwargs["slug"]
        )
        return super().dispatch(request, *args, **kwargs)

    def get_form_kwargs(self):
        # Форме нужно исследование для проверки уникальности имени.
        kwargs = super().get_form_kwargs()
        kwargs["research"] = self.research
        return kwargs

    def form_valid(self, form):
        response = super().form_valid(form)
        messages.success(self.request, f"Файл «{self.object.name}» загружен.")
        return response

    def get_success_url(self):
        return self.research.get_absolute_url()

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        return self.get_mixin_context(context, research=self.research)


@login_required
@require_POST
def file_change_status(request, file_id):
    """Архивировать, удалить или восстановить файл (только POST + CSRF).

    Файлы чужих исследований (не модератору) — 404.
    """
    file = get_object_or_404(
        ResearchFile.objects.filter(
            research__in=Research.objects.editable_by(request.user)
        ),
        pk=file_id,
    )
    form = FileStatusForm(request.POST)
    if not form.is_valid():
        messages.error(request, "Некорректный статус файла.")
    else:
        new_status = form.cleaned_data["status"]
        if new_status == file.status:
            # Повторная «отмена» ничего не меняет (найдено тестами ПР15).
            messages.info(
                request,
                f"Файл «{file.name}» уже имеет статус "
                f"«{file.get_status_display()}».",
            )
        elif (
            new_status == ResearchFile.Status.ACTIVE
            and ResearchFile.objects.name_taken(
                file.research, file.name, exclude_pk=file.pk
            )
        ):
            messages.error(
                request,
                f"Нельзя восстановить «{file.name}»: в исследовании уже "
                "есть доступный файл с таким именем.",
            )
        else:
            file.status = new_status
            file.save(update_fields=["status"])
            messages.success(
                request,
                f"Статус файла «{file.name}»: {file.get_status_display()}.",
            )
    return redirect(safe_next_url(request) or file.get_absolute_url())


def safe_next_url(request):
    """Адрес из поля next, только если он ведёт на этот же сайт.

    Без проверки POST с next=https://чужой-сайт перенаправлял пользователя
    за пределы сервиса (открытый редирект, найдено тестами ПР15).
    """
    next_url = request.POST.get("next")
    if next_url and url_has_allowed_host_and_scheme(
        next_url,
        allowed_hosts={request.get_host()},
        require_https=request.is_secure(),
    ):
        return next_url
    return None
