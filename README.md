# Сервис хранения результатов исследований

Веб-приложение на **Python + Django** для хранения результатов научных
исследований: описаний исследований, их авторов и категорий, а также файлов
с данными (таблицы измерений, отчёты, архивы, скрипты обработки).
Учебный сквозной проект по дисциплине «Бэкенд-разработка»: каждая практическая
работа (ПР1–ПР15) развивает одно и то же приложение — от консольного скрипта
до Django-сайта с базой данных, админ-зоной, формами, загрузкой файлов
классовыми представлениями (CBV) и учётными записями пользователей.

---

## Содержание

1. [Назначение](#назначение)
2. [Целевая аудитория](#целевая-аудитория)
3. [Предметная область](#предметная-область)
4. [Возможности](#возможности)
5. [Быстрый старт](#быстрый-старт)
6. [Запуск вручную через venv](#запуск-вручную-через-venv)
7. [Страницы приложения](#страницы-приложения)
8. [Структура проекта](#структура-проекта)
9. [Модели и формы](#модели-и-формы)
10. [Тесты и проверка кода](#тесты-и-проверка-кода)
11. [Ход разработки по практическим работам](#ход-разработки-по-практическим-работам)
12. [Частые проблемы](#частые-проблемы)
13. [План развития](#план-развития)

---

## Назначение

Результаты исследований часто разбросаны по личным папкам, почте и флешкам:
трудно найти нужную таблицу, понять, к какой работе относится файл, и не
потерять старые версии данных.

Сервис собирает всё в одном месте:

- хранит карточку каждого исследования (название, описание, дата, категория, автор);
- позволяет прикладывать к исследованию файлы результатов и скачивать их;
- проверяет файлы при загрузке: допустимый формат, размер до 50 МБ, имя файла
  не повторяется внутри одного исследования;
- не теряет историю: файлы не стираются, а переводятся в статус «В архиве» или
  «Удалён» и могут быть восстановлены;
- ищет исследования и файлы по тексту, категории, автору, периоду, формату, размеру;
- считает статистику: объём хранилища, распределение по категориям, авторам и форматам.

## Целевая аудитория

- **Исследователи и аспиранты** — сохраняют результаты своих работ.
- **Руководители научных групп** — смотрят, кто над чем работает и какие данные получены.
- **Сотрудники лабораторий** — находят и скачивают общие данные.
- **Администратор** — ведёт справочники авторов и категорий в админ-зоне.

## Предметная область

| Сущность | Что это | Основные поля |
|---|---|---|
| **Исследование** (`Research`) | научная работа | название, описание, дата проведения, категория, автор, slug |
| **Файл** (`ResearchFile`) | файл результата исследования | имя, формат, размер, дата загрузки, статус, сам файл |
| **Автор** (`Author`) | автор исследований | имя, e-mail, организация |
| **Категория** (`Category`) | область науки | название, описание |

```
Category 1 ──< Research >── 1 Author
                  1
                  │
                  ^
             ResearchFile
```

Правила:

- допустимые форматы файлов: pdf, docx, xlsx, csv, txt, zip, py, ipynb, png, jpg;
- максимальный размер файла — 50 МБ; файл от 10 МБ считается **большим**
  (признак вычисляет база данных);
- имя файла уникально среди хранимых (доступных и архивных) файлов исследования,
  без учёта регистра; имя удалённого файла можно использовать снова;
- статусы файла: **Доступен**, **В архиве**, **Удалён**; восстановить удалённый файл
  нельзя, если его имя уже занято;
- дата исследования не может быть в будущем;
- у одного автора не может быть двух исследований с одинаковым названием;
- нельзя удалить автора или категорию, у которых есть исследования (`PROTECT`);
  при удалении исследования удаляются и его файлы (`CASCADE`).

## Возможности

**Сайт**

- главная: сводка хранилища и недавно загруженные файлы;
- исследования: форма фильтрации (поиск без учёта регистра, в том числе
  по-русски; категория, автор, период, наличие файлов), сортировка, пагинация
  с сохранением фильтров;
- создание и редактирование исследования;
- страница исследования: описание, автор, категория, таблица файлов, загрузка
  нового файла, скачивание, перевод в архив / удаление / восстановление;
- файлы: фильтры по формату, категории, статусу, размеру; сортировка; пагинация;
- поиск файлов по формату и диапазону размера;
- авторы и категории с их исследованиями;
- статистика хранилища;
- учётные записи (ПР14): регистрация (с профилем автора), вход и выход,
  профиль, смена и восстановление пароля по e-mail;
- «Мои исследования»; создавать исследования может только вошедший
  пользователь, изменять исследование и его файлы — только его автор
  или модератор (группа «Модераторы исследований»).

**Админ-зона** (`/admin/`)

- исследования, файлы, авторы, категории: поиск, фильтры, редактирование в списке,
  иерархия по датам, автодополнение связей;
- файлы исследования и исследования автора редактируются на их страницах (inlines);
- массовые действия с файлами: «Сделать доступными», «Перенести в архив»,
  «Пометить удалёнными».

**Консольная версия** (ПР1–ПР3) сохранена: `python main.py`.

---

## Быстрый старт

Требуется **Python 3.11+** (проверено на 3.12) и Windows PowerShell.

```powershell
cd research_storage
powershell -ExecutionPolicy Bypass -File setup.ps1
.\venv\Scripts\python.exe manage.py createsuperuser
.\venv\Scripts\python.exe manage.py runserver
```

Откройте:

- сайт — http://127.0.0.1:8000/
- админ-зона — http://127.0.0.1:8000/admin/ (логин и пароль из `createsuperuser`)

`setup.ps1` создаёт виртуальное окружение, ставит зависимости, собирает базу
SQLite из JSON, применяет миграции и переносит данные в модели Django.

## Запуск вручную через venv

```powershell
cd research_storage

# 1. Виртуальное окружение
py -m venv venv
venv\Scripts\activate          # в начале строки появится (venv)

# 2. Зависимости
pip install -r requirements.txt

# 3. Данные: JSON -> SQLite (ПР7) -> таблицы Django (ПР9) — один раз
python -m db.import_json
python manage.py migrate
python manage.py transfer_pr7_data

# 4. Администратор (один раз) и запуск
python manage.py createsuperuser
python manage.py runserver
```

В следующие разы достаточно:

```powershell
cd research_storage
venv\Scripts\activate
python manage.py runserver
```

Если `activate` пишет «выполнение сценариев отключено», выполните один раз
`Set-ExecutionPolicy -Scope CurrentUser RemoteSigned` или вызывайте Python напрямую:
`venv\Scripts\python.exe manage.py runserver`.

| Что | Команда |
|---|---|
| Консольная версия (ПР1–ПР3) | `python main.py` |
| Тесты | `pytest -v` |
| Проверка стиля | `flake8` |
| Своя страница 404 | `$env:DJANGO_DEBUG="0"; python manage.py runserver` |
| Проверить исходную базу ПР7 | `python -m db.inspect_source_db` |
| Выйти из venv | `deactivate` |

При `DEBUG=True` (по умолчанию) справа на страницах есть **Django Debug Toolbar**
с SQL-запросами страницы. Загруженные файлы сохраняются в папку `media/`.

---

## Страницы приложения

| Страница | URL |
|---|---|
| Главная | `/` |
| Исследования | `/researches/` |
| Новое исследование | `/researches/new/` |
| Исследование | `/researches/<slug>/`, например `/researches/vliianie-temperatury-na-rost-bakterii-1/` |
| Редактирование исследования | `/researches/<slug>/edit/` |
| Загрузка файла | `/researches/<slug>/upload/` |
| Статистика | `/researches/statistics/` |
| Файлы | `/files/` |
| Файл | `/files/<id>/` |
| Смена статуса файла (POST) | `/files/<id>/status/` |
| Поиск файлов по формату | `/files/search/?ext=csv&min_kb=0&max_kb=20000` |
| Авторы | `/authors/`, `/authors/<id>/` |
| Категории | `/categories/`, `/categories/<id>/` |
| Мои исследования | `/researches/mine/` |
| Вход / выход (POST) | `/users/login/`, `/users/logout/` |
| Регистрация | `/users/register/`, `/users/register/done/` |
| Профиль | `/users/profile/` |
| Смена пароля | `/users/password-change/` |
| Восстановление пароля | `/users/password-reset/` → письмо → `/users/reset/<uid>/<token>/` |
| Админ-зона | `/admin/` |

### Пользователи и права (ПР14)

- Модель `users.User(AbstractUser)` с полем `name`, `AUTH_USER_MODEL = 'users.User'`.
  Модель использует прежнюю таблицу `auth_user` (`db_table`), поэтому база
  и созданный ранее суперпользователь сохранились.
- Учётная запись связана с автором: `Author.user` (`OneToOneField`,
  `user.author`). При регистрации профиль автора создаётся автоматически,
  авторов из исходных данных администратор привязывает к учётным записям
  в админ-зоне (поле «Учётная запись» у автора).
- Владелец нового исследования назначается на сервере в `form_valid()`
  (`form.instance.author = request.user.author`), поля «Автор» в форме нет.
- Доступ: `LoginRequiredMixin` / `login_required`; чужие исследования и файлы
  исключены из `get_queryset()` → 404 (`Research.objects.editable_by(user)`).
  Кнопки изменения в шаблонах скрываются фильтром `editable_by`, но проверка
  выполняется именно в представлениях.
- Группа «Модераторы исследований» создаётся миграцией
  `users/0003_moderators_group` с правами `view/change_research`,
  `view/change_researchfile` и собственным `researches.moderate_research`
  (`Meta.permissions`). Модератор изменяет любые исследования, в навигации —
  бейдж «Модератор» (контекстный процессор `users.context_processors`).
- Почта: `EMAIL_BACKEND` filebased, письма сохраняются в `sent_emails/`
  (в Git не хранится).

Права из кода (`python manage.py shell`):

```python
from django.contrib.auth.models import Group, Permission
from users.models import User
user = User.objects.get(username="user_a")
user.groups.add(Group.objects.get(name="Модераторы исследований"))
perm = Permission.objects.get(codename="moderate_research")
user.user_permissions.add(perm)        # индивидуальное разрешение
User.objects.get(pk=user.pk).has_perm("researches.moderate_research")  # True
user.user_permissions.remove(perm)
```

Все страницы, кроме смены статуса файла и страницы 404, реализованы
классовыми представлениями (ПР13):

| Класс | Базовый класс Django | Страница |
|---|---|---|
| `HomePageView` | `TemplateView` | главная |
| `ResearchListView` | `DataMixin, ListView` | исследования: фильтры в `get_queryset()`, форма и общее число в `get_context_data()` |
| `ResearchDetailView` | `DataMixin, DetailView` | карточка исследования (по slug) |
| `ResearchCreateView` / `ResearchUpdateView` | `DataMixin, SuccessMessageMixin, CreateView / UpdateView` | создание и редактирование с прежней `ResearchForm` |
| `StatisticsView` | `DataMixin, TemplateView` | статистика |
| `FileListView`, `FileDetailView` | `DataMixin, ListView / DetailView` | файлы (8 на странице) |
| `FileSearchView` | `DataMixin, TemplateView` | поиск файлов |
| `FileUploadView` | `DataMixin, CreateView` | загрузка файла (`get_form_kwargs()` передаёт исследование в форму) |
| `AuthorListView`, `AuthorDetailView`, `CategoryListView`, `CategoryDetailView` | `DataMixin, ListView / DetailView` | авторы и категории (10 на странице) |
| `file_change_status` | функция с `@require_POST` | смена статуса файла (только POST + CSRF) |

Примесь `DataMixin` (`research_service/utils.py`) задаёт заголовок страницы
(`title_page` → переменная `title` → вкладка «… – Хранилище исследований»),
число записей на странице (`paginate_by = 6`) и метод `get_mixin_context()`
для динамических заголовков и дополнительных данных. Пагинация сохраняет
параметры фильтрации через `{% querystring %}`; несуществующая страница → 404.

---

## Структура проекта

```
research_storage/
├── README.md               — это описание
├── requirements.txt        — зависимости
├── setup.ps1               — настройка одной командой
├── setup.cfg, pytest.ini   — настройки flake8 и pytest
├── conftest.py             — общие фикстуры тестов (ПР15)
├── manage.py
│
├── main.py                 — консольное меню (ПР1–ПР3)
├── storage.py              — JSON <-> объекты (ПР2–ПР3)
├── utils.py                — безопасный ввод (ПР2)
├── models/                 — классы Category, Author, Research, ResearchFile (ПР3)
├── tests/                  — тесты консольной версии
│                             (тесты Django — в <приложение>/tests/)
│
├── data/
│   ├── categories.json, authors.json, researches.json, files.json — исходные данные
│   └── research.sqlite     — база SQLite (ПР7)
├── sql/schema.sql, sql/queries.sql   — схема и 13 SQL-запросов (ПР7)
├── db/                     — подключение, импорт JSON, инспекция базы (ПР7, ПР9)
│
├── research_service/       — конфигурация Django (settings, urls),
│                             utils.py — примесь DataMixin (ПР13)
├── homepage/               — главная, 404, контекстный процессор, фильтр kbsize,
│                             команда transfer_pr7_data, общие утилиты
├── researches/             — исследования: модель, формы, админка, статистика
├── files/                  — файлы: модель, менеджер, формы загрузки, админка
├── authors/                — авторы
├── categories/             — категории
├── users/                  — пользователи: модель, формы, вход/регистрация, профиль
│
├── templates/              — base.html, 404.html, include-шаблоны,
│                             registration/ — вход, регистрация, профиль, пароли
├── static/                 — css/style.css, js/main.js, img/logo.svg
└── media/                  — загруженные файлы (создаётся автоматически)
```

База Django — файл `db.sqlite3` (создаётся `migrate`, в Git не хранится).

---

## Модели и формы

**Модели**

- `researches.Research` — `title`, `slug` (Unidecode + id), `description`,
  `category` (FK), `author` (FK), `research_date`;
  `ResearchQuerySet`: `with_related()`, `with_file_stats()`, `without_files()`, `in_category()`.
- `files.ResearchFile` — `research` (FK), `name`, `file` (FileField), `extension`
  (определяется по имени), `size_kb`, `is_large` (GeneratedField), `uploaded_at`,
  `status` (TextChoices); методы `archive()`, `mark_deleted()`, `restore()`;
  `FileQuerySet`: `active()`, `archived()`, `deleted()`, `stored()`, `of_type()`,
  `name_taken()`, `with_related()`.
- `authors.Author` — `name`, `email` (уникальный), `organization`.
- `categories.Category` — `name` (уникальное), `description`.

**Формы**

- `ResearchFilterForm` (`forms.Form`) — фильтр исследований; проверяет, что начало
  периода не позже конца; некорректные значения не роняют страницу;
- `ResearchForm` (`ModelForm`) — создание/редактирование: дата не в будущем,
  название уникально у автора (при редактировании само исследование не учитывается);
- `FileUploadForm` (`ModelForm`) — загрузка файла: формат, размер, пустой файл,
  уникальность имени; имя, размер и формат заполняются автоматически;
- `FileStatusForm` — смена статуса файла только POST-запросом с CSRF-токеном.

Поиск и проверки уникальности без учёта регистра работают и для кириллицы:
встроенные `LOWER`/`iexact` в SQLite понимают только латиницу, поэтому функция
`LOWER` подменяется Python-версией при подключении (`homepage/apps.py`).

---

## Тесты и проверка кода

Автоматизированные тесты (ПР15) — **pytest + pytest-django**, 228 тестов.
Тестовая база создаётся автоматически и удаляется после запуска, рабочая
`db.sqlite3` не меняется.

```powershell
pytest                                   # все тесты (подробный вывод -v задан в pytest.ini)
pytest researches                        # тесты одного приложения
pytest files/tests/test_views.py         # один модуль
pytest files/tests/test_views.py::test_get_not_allowed   # один тест
pytest -k "foreign"                      # тесты, в имени которых есть слово
pytest -x                                # остановиться на первой ошибке
pytest --collect-only -q                 # только список найденных тестов
flake8                                   # PEP 8 (замечаний быть не должно)
python manage.py check
```

`pytest.ini`: `DJANGO_SETTINGS_MODULE`, `python_files = test_*.py`,
`testpaths` (каталоги приложений), `addopts = -v --tb=short`.
`conftest.py` (рядом с `manage.py`) — общие фикстуры: два пользователя с
профилями авторов (`user`, `other_user`), модератор, суперпользователь,
клиенты с выполненным входом (`owner_client`, `other_client`,
`moderator_client`, `admin_client`), исследования обоих пользователей,
файлы во всех статусах, данные формы, временный `MEDIA_ROOT`.

| Каталог | Модули | Что проверяется |
|---|---|---|
| `researches/tests/` | `test_models`, `test_managers`, `test_forms`, `test_urls`, `test_views`, `test_statistics` | связи и slug, `ResearchQuerySet` (`owned_by`, `editable_by` — параметризованный тест), правила формы (дата, дубликат названия, `exclude(pk)` при редактировании), маршруты, списки/пагинация/фильтры, «Мои исследования», создание и редактирование, доступ к чужому (404), статистика |
| `files/tests/` | `test_models`, `test_managers`, `test_forms`, `test_views` | формат, `GeneratedField`, статусы (`active/archived/deleted/stored` — параметризованный тест), занятость имени (удалённый файл имя не занимает), загрузка, смена статуса только POST, чужие файлы (404), повторная смена статуса, безопасный `next` |
| `users/tests/` | `test_models`, `test_forms`, `test_views`, `test_permissions` | пользовательская модель и хеширование пароля, регистрация, вход/выход, профиль (логин не меняется), смена и восстановление пароля по письму, группы и разрешения, контекстный процессор |
| `homepage/tests/`, `authors/tests/`, `categories/tests/` | `test_views` | главная, 404, контекстный процессор, страницы админки, авторы и категории |
| `tests/` | `test_*.py` | классы консольной версии (ПР1–ПР3) |

Ошибки, найденные тестами ПР15 и исправленные в `files/views.py`:

1. **Открытый редирект.** Смена статуса возвращала пользователя по полю
   `next` без проверки: POST с `next=https://evil.example.com/` уводил на чужой
   сайт (`test_redirect_to_external_next_blocked`: ожидалось `/files/1/`,
   получено `https://evil.example.com/`). Теперь адрес проверяется
   `url_has_allowed_host_and_scheme()`.
2. **Повторная смена статуса.** Повторное «удаление» удалённого файла
   пересохраняло запись и сообщало об успехе
   (`test_repeated_status_change_is_noop`). Теперь запись не меняется,
   выводится «Файл … уже имеет статус …».

---

## Ход разработки по практическим работам

Каждая работа — отдельный коммит Git (`git log --oneline`), поэтому можно
посмотреть проект на любом этапе. ПР4 и ПР8 — контрольные работы, кода для них нет.

| ПР | Тема | Что появилось в проекте |
|---|---|---|
| ПР1 | Основы Python, Git | README, `main.py`: проверка формата и размера файла, статус загрузки, возраст исследования |
| ПР2 | Коллекции, модули, файлы, исключения | модули `researches.py`, `files.py`, `storage.py`, `utils.py`; JSON; меню; аннотации типов; pytest, flake8 |
| ПР3 | ООП | пакет `models/`: `Category`, `Author`, `Research`, `ResearchFile`; связи объектов; `@staticmethod`, `@classmethod`; «мягкое» удаление файла |
| ПР5 | Основы Django | проект `research_service`, приложения `homepage`, `researches`, `files`; маршруты, Bootstrap, своя 404; данные из JSON |
| ПР6 | Шаблоны | `base.html`, `{% extends/block/include %}`, пространства имён URL, фильтры, свои CSS/JS/логотип |
| ПР7 | SQL, SQLite | схема 4 таблиц, 13 SQL-запросов, пакет `db/`, импорт JSON; поиск файлов и статистика на `sqlite3` |
| ПР9 | Django ORM | модели и миграции, приложения `authors`, `categories`; перенос данных из базы ПР7; фильтры, поиск, сортировка, пагинация, агрегаты (20 ORM-выражений) |
| ПР10 | Админ-зона, расширенный ORM | Django Admin, статусы `TextChoices` с миграцией данных, менеджеры/QuerySet, `GeneratedField`, slug + `get_absolute_url()`, контекстный процессор, Debug Toolbar, pytest-django |
| ПР11 | Формы | форма фильтрации, `ModelForm` исследования с проверками, загрузка файлов, смена статуса POST + CSRF, сообщения |
| ПР13 | Классовые представления | `TemplateView`, `ListView`, `DetailView`, `CreateView`, `UpdateView`, пагинация с сохранением фильтров, `get_queryset()` / `get_context_data()` / `form_valid()`, примесь `DataMixin` |
| ПР14 | Пользователи | `AbstractUser` + `AUTH_USER_MODEL`, связь с автором, `LoginView`/`LogoutView`, регистрация (`UserCreationForm`), профиль, смена и восстановление пароля, файловая почта, `LoginRequiredMixin`, ограничение `get_queryset()`, группа и собственное разрешение, контекстный процессор |
| ПР15 | Тестирование | pytest + pytest-django, `pytest.ini`, каталоги `tests/` в приложениях, общие фикстуры в `conftest.py`, тесты моделей, менеджеров, форм, маршрутов, представлений, пользователей и разграничения доступа, параметризация; найдены и исправлены 2 ошибки |

### ORM-выражения (ПР9–ПР10)

`count()`, `get_object_or_404()`, `filter()` по одному и нескольким условиям,
`filter(research__category_id=...)` по связанной модели, `__range`, `__gte/__lte`,
`exclude(pk__in=подзапрос)`, `Lower()` + `Q | Q` для поиска по нескольким полям,
`order_by()`, `select_related()`, `prefetch_related(Prefetch(...))`, `only()`,
`values_list(flat=True).distinct()`, `aggregate(Count, Sum, Max)`,
`annotate(Count(..., filter=Q(...)), Sum(...))`, `values().annotate(Count, Sum, Avg)`,
`annotate().filter(researches_count__gt=2)` (аналог HAVING), `Count(distinct=True)`,
`exists()`, `update_or_create()`, `update()` в действиях админки, `Paginator.get_page()`.

### SQL-запросы (ПР7)

В `sql/queries.sql`: список исследований (`JOIN`), исследования категории (`WHERE`),
поиск `LIKE`, период `BETWEEN`, файлы исследования, поиск файлов по формату и размеру,
файл с данными четырёх таблиц, общая статистика (`COUNT`, `SUM`, `CASE`, `MAX`),
категории (`LEFT JOIN` + `GROUP BY`), авторы (`GROUP BY`, `HAVING`), форматы (`AVG`),
исследования без файлов (`NOT IN`).

---

## Частые проблемы

| Проблема | Решение |
|---|---|
| `py` / `python` не найден | установите Python 3.11+ с python.org, отметьте «Add to PATH» |
| `InconsistentMigrationHistory ... users.0001_initial` на базе, созданной до ПР14 | один раз отметьте начальную миграцию пользователей применённой (таблица `auth_user` уже есть): `python manage.py shell -c "from django.db import connection; from django.utils import timezone; connection.cursor().execute('insert into django_migrations(app, name, applied) values (%s, %s, %s)', ['users', '0001_initial', timezone.now()])"`, затем `python manage.py migrate` |
| Не приходит письмо восстановления пароля | письма не отправляются, а сохраняются файлами в `sent_emails/`; у учётной записи должен быть указан этот e-mail |
| «выполнение сценариев отключено» при `activate` | `Set-ExecutionPolicy -Scope CurrentUser RemoteSigned` или `venv\Scripts\python.exe ...` |
| `no such table: researches_research` | не выполнены `migrate` и `transfer_pr7_data` |
| `Нет базы ...research.sqlite` | сначала `python -m db.import_json` |
| 404 выглядит как техническая страница | так при `DEBUG=True`; для своей страницы `DJANGO_DEBUG=0` |
| Не скачивается загруженный файл | файлы раздаются сервером разработки только при `DEBUG=True` |
| Кракозябры в консольной версии | Windows Terminal / PowerShell с UTF-8 (`chcp 65001`) |

## План развития

- REST API;
- предпросмотр файлов (PDF, изображения, первые строки CSV);
- контейнеризация (Docker) и CI/CD.
