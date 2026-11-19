# Сервис хранения результатов исследований

## Назначение
Приложение для хранения результатов научных исследований: описаний
исследований и файлов с данными (отчёты, таблицы измерений, архивы,
скрипты обработки). Сервис помогает не терять результаты, быстро находить
нужное исследование и контролировать, какие файлы к нему приложены.

## Целевая аудитория
- исследователи и аспиранты, которые сохраняют результаты своих работ;
- руководители научных групп, которым нужен обзор исследований;
- сотрудники лабораторий, работающие с общими данными.

## Предметная область
Каждое исследование относится к категории (области науки), имеет автора,
название, описание и дату проведения. К исследованию прикладываются файлы
результатов. Для файлов действуют правила: допустимы только определённые
форматы, размер файла ограничен, а имена файлов внутри одного исследования
не повторяются.

## Основные сущности
- исследование;
- файл результата;
- автор;
- категория.

## Основные функции
- проверка допустимости формата файла по расширению;
- проверка размера файла перед загрузкой;
- определение статуса загрузки файла;
- определение «возраста» исследования по дате проведения.

## Возможности (ПР2)
- просмотр, поиск и сортировка исследований;
- отбор исследований по категории и за период;
- просмотр файлов исследования и их суммарного размера;
- проверка файла перед загрузкой (формат, размер);
- добавление файла с проверкой уникальности имени в исследовании;
- удаление файла, добавление исследования.

## Объектная модель (ПР3)
| Класс | Атрибуты | Поведение |
|---|---|---|
| Category | id, name, description | from_data() (@classmethod) |
| Author | id, name, email, organization | validate_email() (@staticmethod), from_data() |
| Research | id, title, category: Category, author: Author, research_date, description | matches(), age_days(), date_value |
| ResearchFile | id, research: Research, name, size_kb, uploaded_at, is_deleted | delete(), restore(), is_large(), extension, validate_extension(), validate_size() |

Удалённый файл не стирается из списка (is_deleted = True) и не занимает имя.

## Структура проекта
- main.py — точка запуска и меню;
- models/categories.py — класс Category;
- models/authors.py — класс Author и функции работы с авторами;
- models/researches.py — класс Research и функции коллекции исследований;
- models/files.py — класс ResearchFile и функции работы с файлами;
- storage.py — сохранение и загрузка данных (JSON);
- utils.py — безопасный ввод чисел и дат;
- data/ — JSON-файлы данных;
- tests/ — автоматизированные тесты.

## Запуск
    pip install -r requirements.txt
    python main.py
    pytest
    flake8

## Веб-приложение Django (ПР5)
Django-проект `research_service` добавлен в корень репозитория рядом с
консольной версией (консольная версия и JSON-хранилище сохранены).

| Страница | URL | Приложение |
|---|---|---|
| Главная | / | homepage |
| Список исследований | /researches/ | researches |
| Исследование и его файлы | /researches/<id>/ | researches |
| Список файлов | /files/ | files |
| Файл | /files/<id>/ | files |

Запуск: `python manage.py migrate`, `python manage.py transfer_pr7_data`,
`python manage.py runserver`, затем http://127.0.0.1:8000/.
Собственная страница 404 видна при `DJANGO_DEBUG=0`.

## Шаблоны Django (ПР6)
- `templates/base.html` — базовый шаблон (`{% block %}`), шапка и подвал вынесены
  в `templates/includes/` и подключаются через `{% include %}`;
- шаблоны приложений: `researches/templates/researches/`, `files/templates/files/`;
- карточка исследования и статус файла — переиспользуемые include-шаблоны;
- маршруты с пространствами имён (`app_name`), ссылки через `{% url %}`;
- фильтры: `date`, `filesizeformat`, `length`, `upper`, `lower`, `truncatechars`,
  `truncatewords`, `default`;
- статические файлы: `static/css/style.css`, `static/js/main.js`, `static/img/logo.svg`.

## База данных SQLite (ПР7)
Путь данных: SQLite → SQL → sqlite3 → Django views → шаблоны.

- `sql/schema.sql` — таблицы `categories`, `authors`, `researches`, `files`
  (первичные и внешние ключи, UNIQUE, CHECK-ограничения, индексы);
- `sql/queries.sql` — 13 запросов (WHERE, LIKE, BETWEEN, JOIN до четырёх таблиц,
  подзапрос NOT IN, COUNT/SUM/AVG/MAX, GROUP BY, HAVING), значения передаются параметрами `?`;
- `db/database.py` — подключение (`PRAGMA foreign_keys = ON`, `sqlite3.Row`);
- `db/import_json.py` — перенос данных из JSON: `python -m db.import_json`;
- `data/research.sqlite` — файл базы данных.

Новые страницы: `/files/search/?ext=csv&min_kb=0&max_kb=20000` (поиск файлов по формату
и размеру) и `/researches/statistics/` (статистика хранилища).

## Django ORM (ПР9)
Модели: `categories.Category`, `authors.Author` (новые приложения),
`researches.Research` (ForeignKey на Category и Author, `PROTECT`) и
`files.ResearchFile` (ForeignKey на Research, `CASCADE`, `related_name="files"`).
Данные базы ПР7 переносятся командой `python manage.py transfer_pr7_data`;
`python -m db.inspect_source_db` проверяет исходную базу перед переносом.

Использованные ORM-выражения:
1. `count()` — счётчики на главной;
2. `get_object_or_404()` — исследование, файл, автор, категория по id;
3. `filter(category_id=...)`, `filter(author_id=...)` — фильтр по одному условию;
4. `filter(research_date__gte=...)`, `filter(research_date__lte=...)` — несколько условий;
5. `filter(research__category_id=...)` — фильтр по полю связанной модели;
6. `filter(size_kb__range=(...))`, `size_kb__gte` — диапазон размера;
7. `exclude(pk=...)`, `exclude(pk__in=подзапрос)` — исключение записей;
8. `Lower()` + `Q | Q` — поиск по нескольким полям без учёта регистра;
9. `order_by()` — сортировка по выбору пользователя;
10. `select_related()` — исследования с категорией и автором, файлы с исследованием;
11. `prefetch_related(Prefetch(...))` — исследования автора;
12. `only("id", "name")` — сокращённый набор полей;
13. `values_list("extension", flat=True).distinct()` — список форматов;
14. `aggregate(Count, Sum, Max)` — общая статистика;
15. `annotate(Count("files", filter=Q(...)), Sum(...))` — файлы исследования;
16. `values("extension").annotate(Count, Sum, Avg)` — группировка по форматам;
17. `annotate().filter(researches_count__gt=2)` — аналог HAVING;
18. `Count(..., distinct=True)` — исследования по категориям без дублей;
19. `update_or_create()`, `get_or_create()` — перенос данных;
20. `Paginator.get_page()` — постраничный вывод с сохранением параметров (`{% querystring %}`).

Новые страницы: `/authors/`, `/categories/`. Собственный фильтр шаблонов
`kbsize` (`homepage/templatetags/storage_tags.py`) выводит размер из КБ.
Поиск по кириллице без учёта регистра: функция SQLite `LOWER` подменяется
Python-функцией при подключении (`homepage/apps.py`).

## Админ-зона и расширенный ORM (ПР10)
- Django Admin (`/admin/`): исследования, файлы, авторы, категории — `list_display`,
  поиск, фильтры, `list_editable`, `date_hierarchy`, `autocomplete_fields`,
  встроенные файлы исследования и исследования автора (inlines), действия
  «Сделать доступными / Перенести в архив / Пометить удалёнными»;
- `ResearchFile.Status` (TextChoices): ACTIVE / ARCHIVED / DELETED; поле `is_deleted`
  заменено поэтапно: добавление поля → миграция данных → удаление старого поля;
- `FileQuerySet`: `active()`, `archived()`, `deleted()`, `stored()`, `of_type()`,
  `name_taken()`, `with_related()`; `ResearchQuerySet`: `with_file_stats()`,
  `without_files()`, `in_category()`, `with_related()`;
- `ResearchFile.is_large` — `GeneratedField` (вычисляется базой: размер ≥ 10 МБ);
- `Research.slug` — латиница через Unidecode (`rost-bakterii-5`), страница исследования
  `/researches/<slug>/`, метод `get_absolute_url()`;
- контекстный процессор `homepage.context_processors.storage_info` (заполненность
  хранилища в подвале каждой страницы);
- Django Debug Toolbar (только при DEBUG);
- тесты pytest-django: `researches/tests.py`, `files/tests.py`, `homepage/tests.py`.

## План развития
На следующих этапах планируется:
- разработка веб-приложения;
- подключение базы данных;
- реализация пользователей;
- разработка API;
- контейнеризация приложения;
- настройка CI/CD.
