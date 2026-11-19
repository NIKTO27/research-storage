"""Перенос признака is_deleted в новое поле status."""
from django.db import migrations


def forwards(apps, schema_editor):
    ResearchFile = apps.get_model("files", "ResearchFile")
    ResearchFile.objects.filter(is_deleted=True).update(status="deleted")
    ResearchFile.objects.filter(is_deleted=False).update(status="active")


def backwards(apps, schema_editor):
    ResearchFile = apps.get_model("files", "ResearchFile")
    ResearchFile.objects.filter(status="deleted").update(is_deleted=True)
    ResearchFile.objects.exclude(status="deleted").update(is_deleted=False)


class Migration(migrations.Migration):

    dependencies = [
        ("files", "0002_file_status"),
    ]

    operations = [
        migrations.RunPython(forwards, backwards),
    ]
