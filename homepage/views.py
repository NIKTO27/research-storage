from django.http import HttpResponse


def page(title, content):
    """Общий каркас HTML-страницы проекта (Bootstrap 5.3 через CDN)."""
    bootstrap = (
        "https://cdn.jsdelivr.net/npm/bootstrap@5.3.3"
        "/dist/css/bootstrap.min.css"
    )
    return f"""<!DOCTYPE html>
<html lang="ru">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1">
    <title>{title}</title>
    <link rel="stylesheet" href="{bootstrap}">
</head>
<body>
    <nav class="nav bg-dark mb-4">
        <a class="nav-link text-white" href="/">Главная</a>
        <a class="nav-link text-white" href="/researches/">Исследования</a>
        <a class="nav-link text-white" href="/files/">Файлы</a>
    </nav>
    <main class="container">{content}</main>
</body>
</html>"""


def index(request):
    content = """
    <h1 class="display-5">Хранилище результатов исследований</h1>
    <p class="lead">Исследования, их авторы, категории и файлы с данными.</p>
    <a href="/researches/" class="btn btn-primary me-2">Исследования</a>
    <a href="/files/" class="btn btn-secondary">Файлы</a>
    """
    return HttpResponse(page("Хранилище исследований", content))


def page_not_found(request, exception):
    content = """
    <h1 class="text-danger">404 – страница не найдена</h1>
    <p>Проверьте адрес или вернитесь на главную.</p>
    <a href="/" class="btn btn-primary">На главную</a>
    """
    return HttpResponse(
        page("404 – страница не найдена", content), status=404
    )
