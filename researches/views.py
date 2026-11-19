from django.conf import settings
from django.shortcuts import render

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
    researches, files = load_all()
    for research in researches:
        research_files = get_research_files(files, research)
        research.files_count = len(research_files)
        research.files_size_bytes = get_total_size(research_files) * 1024
    return render(
        request,
        "researches/research_list.html",
        {"researches": sort_researches(researches)},
    )


def research_detail(request, research_id):
    researches, files = load_all()
    research = find_research_by_id(researches, research_id)
    if research is None:
        return render(request, "researches/not_found.html", status=404)
    research_files = get_research_files(files, research, include_deleted=True)
    active = [f for f in research_files if not f.is_deleted]
    context = {
        "research": research,
        "files": research_files,
        "total_size_bytes": get_total_size(active) * 1024,
    }
    return render(request, "researches/research_detail.html", context)
