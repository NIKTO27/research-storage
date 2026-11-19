from django.conf import settings
from django.http import HttpResponse

from homepage.views import page
from models.files import get_research_files, get_total_size
from models.researches import find_research_by_id, sort_researches
from storage import load_authors, load_categories, load_files
from storage import load_researches


def load_all():
    """Загрузить объекты проекта ПР3 из JSON-файлов."""
    data = settings.DATA_DIR
    categories = load_categories(data / "categories.json")
    authors = load_authors(data / "authors.json")
    researches = load_researches(
        data / "researches.json", categories, authors
    )
    files = load_files(data / "files.json", researches)
    return researches, files


def research_list(request):
    researches, _ = load_all()
    items = ""
    for research in sort_researches(researches):
        items += (
            f'<a class="list-group-item list-group-item-action" '
            f'href="/researches/{research.id}/">{research}</a>'
        )
    content = f"""
    <h1>Исследования</h1>
    <div class="list-group">{items}</div>
    """
    return HttpResponse(page("Исследования", content))


def research_detail(request, research_id):
    researches, files = load_all()
    research = find_research_by_id(researches, research_id)
    if research is None:
        content = """
        <h1 class="text-danger">Исследование не найдено</h1>
        <a href="/researches/" class="btn btn-outline-secondary">← назад</a>
        """
        return HttpResponse(page("Не найдено", content), status=404)
    research_files = get_research_files(files, research)
    rows = "".join(
        f'<li class="list-group-item"><a href="/files/{f.id}/">{f.name}</a>'
        f" — {f.size_kb} КБ</li>"
        for f in research_files
    ) or '<li class="list-group-item">Файлов нет</li>'
    content = f"""
    <h1>{research.title}</h1>
    <p>{research.description}</p>
    <ul class="list-group mb-3">
        <li class="list-group-item">Категория: {research.category}</li>
        <li class="list-group-item">Автор: {research.author}</li>
        <li class="list-group-item">Дата: {research.date_value:%d.%m.%Y}</li>
    </ul>
    <h2 class="h4">Файлы ({get_total_size(research_files)} КБ)</h2>
    <ul class="list-group mb-3">{rows}</ul>
    <a href="/researches/" class="btn btn-outline-secondary">← назад</a>
    """
    return HttpResponse(page(research.title, content))
