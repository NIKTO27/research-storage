"""Классы предметной области «Хранилище результатов исследований»."""
from .authors import Author
from .categories import Category
from .files import ResearchFile
from .researches import Research

__all__ = ["Author", "Category", "Research", "ResearchFile"]
