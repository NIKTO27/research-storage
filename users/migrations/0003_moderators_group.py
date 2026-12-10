"""Группа «Модераторы исследований» с набором разрешений (ПР14)."""
from django.contrib.auth.management import create_permissions
from django.db import migrations

GROUP_NAME = "Модераторы исследований"
PERMISSIONS = [
    ("researches", "view_research"),
    ("researches", "change_research"),
    ("researches", "moderate_research"),
    ("files", "view_researchfile"),
    ("files", "change_researchfile"),
]


def create_group(apps, schema_editor):
    # Разрешения создаются сигналом post_migrate уже после миграций,
    # поэтому на чистой базе создаём их заранее.
    for app_config in apps.get_app_configs():
        app_config.models_module = True
        create_permissions(app_config, apps=apps, verbosity=0)
        app_config.models_module = None
    Group = apps.get_model("auth", "Group")
    Permission = apps.get_model("auth", "Permission")
    group, _ = Group.objects.get_or_create(name=GROUP_NAME)
    for app_label, codename in PERMISSIONS:
        group.permissions.add(Permission.objects.get(
            content_type__app_label=app_label, codename=codename,
        ))


def delete_group(apps, schema_editor):
    apps.get_model("auth", "Group").objects.filter(name=GROUP_NAME).delete()


class Migration(migrations.Migration):

    dependencies = [
        ("users", "0002_user_name"),
        ("researches", "0005_alter_research_options"),
        ("files", "0005_researchfile_file"),
        ("contenttypes", "0002_remove_content_type_name"),
    ]

    operations = [migrations.RunPython(create_group, delete_group)]
