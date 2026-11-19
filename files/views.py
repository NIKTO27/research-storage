from django.http import HttpResponse

from homepage.views import page
from models.files import find_file_by_id
from researches.views import load_all


def file_list(request):
    _, files = load_all()
    items = ""
    for file in files:
        badge = "secondary" if file.is_deleted else "success"
        state = "удалён" if file.is_deleted else "доступен"
        items += (
            f'<a class="list-group-item list-group-item-action" '
            f'href="/files/{file.id}/">{file.name} — '
            f"{file.research.title} ({file.size_kb} КБ) "
            f'<span class="badge bg-{badge}">{state}</span></a>'
        )
    content = f"""
    <h1>Файлы результатов</h1>
    <div class="list-group">{items}</div>
    """
    return HttpResponse(page("Файлы", content))


def file_detail(request, file_id):
    _, files = load_all()
    file = find_file_by_id(files, file_id)
    if file is None:
        content = """
        <h1 class="text-danger">Файл не найден</h1>
        <a href="/files/" class="btn btn-outline-secondary">← к файлам</a>
        """
        return HttpResponse(page("Файл не найден", content), status=404)
    content = f"""
    <h1>{file.name}</h1>
    <ul class="list-group mb-3">
        <li class="list-group-item">Исследование:
            <a href="/researches/{file.research.id}/">
            {file.research.title}</a></li>
        <li class="list-group-item">Формат: {file.extension}</li>
        <li class="list-group-item">Размер: {file.size_kb} КБ</li>
        <li class="list-group-item">Загружен: {file.uploaded_at}</li>
        <li class="list-group-item">Удалён:
            {"да" if file.is_deleted else "нет"}</li>
    </ul>
    <a href="/files/" class="btn btn-outline-secondary">← назад</a>
    """
    return HttpResponse(page(file.name, content))
