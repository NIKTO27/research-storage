"""Перенос данных из базы ПР7 (data/research.sqlite) в модели Django.

Запуск: python manage.py transfer_pr7_data
Порядок: категории и авторы → исследования → файлы.
Идентификаторы сохраняются, поэтому повторный запуск безопасен.
"""
import sqlite3
from contextlib import closing
from datetime import date

from django.core.management.base import BaseCommand, CommandError
from django.db import transaction

from authors.models import Author
from categories.models import Category
from db.database import DB_PATH
from files.models import ResearchFile
from researches.models import Research


class Command(BaseCommand):
    help = "Перенести данные из базы SQLite ПР7 в модели Django"

    def handle(self, *args, **options):
        if not DB_PATH.exists():
            raise CommandError(
                f"Нет базы {DB_PATH}. Выполните: python -m db.import_json"
            )
        with closing(sqlite3.connect(DB_PATH)) as connection:
            connection.row_factory = sqlite3.Row
            with transaction.atomic():
                self.transfer(connection)
        self.stdout.write(self.style.SUCCESS(
            f"Категорий: {Category.objects.count()}, "
            f"авторов: {Author.objects.count()}, "
            f"исследований: {Research.objects.count()}, "
            f"файлов: {ResearchFile.objects.count()}"
        ))

    def transfer(self, connection):
        for row in connection.execute("SELECT * FROM categories"):
            Category.objects.update_or_create(
                pk=row["id"],
                defaults={
                    "name": row["name"],
                    "description": row["description"],
                },
            )
        for row in connection.execute("SELECT * FROM authors"):
            Author.objects.update_or_create(
                pk=row["id"],
                defaults={
                    "name": row["name"],
                    "email": row["email"],
                    "organization": row["organization"],
                },
            )
        for row in connection.execute("SELECT * FROM researches"):
            Research.objects.update_or_create(
                pk=row["id"],
                defaults={
                    "title": row["title"],
                    "description": row["description"],
                    "category_id": row["category_id"],
                    "author_id": row["author_id"],
                    "research_date": date.fromisoformat(row["research_date"]),
                },
            )
        for row in connection.execute("SELECT * FROM files"):
            file, _ = ResearchFile.objects.get_or_create(
                pk=row["id"],
                defaults={
                    "research_id": row["research_id"],
                    "name": row["name"],
                    "size_kb": row["size_kb"],
                    "uploaded_at": date.fromisoformat(row["uploaded_at"]),
                },
            )
            file.research_id = row["research_id"]
            file.name = row["name"]
            file.size_kb = row["size_kb"]
            file.uploaded_at = date.fromisoformat(row["uploaded_at"])
            file.status = (
                ResearchFile.Status.DELETED if row["is_deleted"]
                else ResearchFile.Status.ACTIVE
            )
            file.save()
