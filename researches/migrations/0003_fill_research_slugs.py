"""Заполнение slug для уже существующих исследований."""
from django.db import migrations
from django.utils.text import slugify
from unidecode import unidecode


def forwards(apps, schema_editor):
    Research = apps.get_model("researches", "Research")
    for research in Research.objects.all():
        base = slugify(unidecode(research.title))[:200] or "research"
        research.slug = f"{base}-{research.pk}"
        research.save(update_fields=["slug"])


class Migration(migrations.Migration):

    dependencies = [
        ("researches", "0002_research_slug"),
    ]

    operations = [
        migrations.RunPython(forwards, migrations.RunPython.noop),
    ]
