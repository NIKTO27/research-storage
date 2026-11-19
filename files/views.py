from django.shortcuts import render

from models.files import find_file_by_id
from researches.views import load_all


def file_list(request):
    _, files = load_all()
    files = sorted(files, key=lambda f: f.uploaded_at, reverse=True)
    return render(request, "files/file_list.html", {"files": files})


def file_detail(request, file_id):
    _, files = load_all()
    file = find_file_by_id(files, file_id)
    if file is None:
        return render(request, "files/not_found.html", status=404)
    return render(request, "files/file_detail.html", {"file": file})
