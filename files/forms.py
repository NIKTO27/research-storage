import math
from pathlib import Path

from django import forms

from .models import (
    ALLOWED_EXTENSIONS,
    MAX_FILE_SIZE_KB,
    ResearchFile,
    get_extension,
)


class FileUploadForm(forms.ModelForm):
    """Загрузка файла результата к исследованию."""

    class Meta:
        model = ResearchFile
        fields = ("file",)
        labels = {"file": "Файл результата"}
        help_texts = {
            "file": (
                "Форматы: " + ", ".join(ALLOWED_EXTENSIONS)
                + f". Не более {MAX_FILE_SIZE_KB // 1024} МБ."
            ),
        }
        widgets = {
            "file": forms.ClearableFileInput(attrs={
                "class": "form-control",
                "accept": ",".join(f".{ext}" for ext in ALLOWED_EXTENSIONS),
            }),
        }

    def __init__(self, *args, research, **kwargs):
        super().__init__(*args, **kwargs)
        self.research = research
        self.fields["file"].required = True

    def clean_file(self):
        uploaded = self.cleaned_data["file"]
        name = Path(uploaded.name).name
        if get_extension(name) not in ALLOWED_EXTENSIONS:
            raise forms.ValidationError(
                f"Формат «{get_extension(name) or 'без расширения'}» "
                "не поддерживается."
            )
        if uploaded.size == 0:
            raise forms.ValidationError("Файл пустой.")
        if uploaded.size > MAX_FILE_SIZE_KB * 1024:
            raise forms.ValidationError(
                f"Файл больше {MAX_FILE_SIZE_KB // 1024} МБ."
            )
        if ResearchFile.objects.name_taken(self.research, name):
            raise forms.ValidationError(
                f"В исследовании уже есть файл «{name}». Переименуйте файл "
                "или удалите старый."
            )
        return uploaded

    def save(self, commit=True):
        """Заполнить имя, размер и исследование по загруженному файлу."""
        file = super().save(commit=False)
        uploaded = self.cleaned_data["file"]
        file.research = self.research
        file.name = Path(uploaded.name).name
        file.size_kb = max(1, math.ceil(uploaded.size / 1024))
        if commit:
            file.save()
        return file


class FileStatusForm(forms.Form):
    """Смена статуса файла (POST-запрос с CSRF-токеном)."""

    status = forms.ChoiceField(choices=ResearchFile.Status.choices)
