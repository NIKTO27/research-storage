"""Формы исследований: фильтрация и ResearchForm с бизнес-правилами."""
from datetime import timedelta

import pytest
from django.utils import timezone

from researches.forms import ResearchFilterForm, ResearchForm


def make_form(author, data, instance=None):
    return ResearchForm(data, author=author, instance=instance)


# ---------- корректные сценарии ----------

def test_valid_form(author, research_form_data):
    form = make_form(author, research_form_data)
    assert form.is_valid(), form.errors


def test_title_spaces_collapsed(author, research_form_data):
    research_form_data["title"] = "  Новое   исследование  почвы "
    form = make_form(author, research_form_data)
    assert form.is_valid()
    assert form.cleaned_data["title"] == "Новое исследование почвы"


def test_today_is_allowed(author, research_form_data):
    research_form_data["research_date"] = timezone.localdate().isoformat()
    assert make_form(author, research_form_data).is_valid()


def test_edit_own_research_without_changes(research, research_form_data):
    # Исследование не конфликтует само с собой: exclude(pk=instance.pk).
    research_form_data["title"] = research.title
    form = make_form(research.author, research_form_data, instance=research)
    assert form.is_valid(), form.errors


def test_same_title_allowed_for_other_author(
    research, other_user, research_form_data
):
    research_form_data["title"] = research.title
    assert make_form(other_user.author, research_form_data).is_valid()


# ---------- некорректные сценарии ----------

def test_future_date_rejected(author, research_form_data):
    tomorrow = timezone.localdate() + timedelta(days=1)
    research_form_data["research_date"] = tomorrow.isoformat()
    form = make_form(author, research_form_data)
    assert not form.is_valid()
    assert form.errors["research_date"] == [
        "Дата исследования не может быть в будущем."
    ]


def test_duplicate_title_for_author_rejected(research, research_form_data):
    research_form_data["title"] = "  РОСТ   бактерий "
    form = make_form(research.author, research_form_data)
    assert not form.is_valid()
    assert "уже есть исследование" in form.non_field_errors()[0]


@pytest.mark.parametrize("field, value", [
    ("title", "Опыт"),
    ("title", ""),
    ("category", ""),
    ("research_date", "не дата"),
])
def test_invalid_fields(author, research_form_data, field, value):
    research_form_data[field] = value
    form = make_form(author, research_form_data)
    assert not form.is_valid()
    assert field in form.errors


def test_author_not_taken_from_data(author, other_user, research_form_data):
    research_form_data["author"] = other_user.author.pk
    form = make_form(author, research_form_data)
    assert "author" not in form.fields


# ---------- форма фильтрации ----------

def test_filter_form_rejects_reversed_period(db):
    form = ResearchFilterForm({
        "date_from": "2026-01-01", "date_to": "2025-01-01",
    })
    assert not form.is_valid()
    assert form.non_field_errors()


def test_filter_form_without_author_field(db):
    form = ResearchFilterForm({"author": "1"}, with_author=False)
    assert "author" not in form.fields
    assert form.is_valid()
