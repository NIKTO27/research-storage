import pytest

from models import Author, Category, Research, ResearchFile
from models.files import (
    add_file,
    delete_file,
    get_research_files,
    get_total_size,
)

RESEARCH = Research(
    1, "Рост бактерий", Category(1, "Биология"),
    Author(1, "Анна", "anna@example.com"), "2026-03-15",
)
OTHER = Research(
    2, "Нейросеть", Category(2, "Информатика"),
    Author(2, "Иван", "ivan@example.com"), "2025-11-02",
)


def test_extension_check_is_case_insensitive():
    assert ResearchFile.validate_extension("Results.CSV")
    assert not ResearchFile.validate_extension("virus.exe")


def test_wrong_format_raises():
    with pytest.raises(ValueError):
        add_file([], RESEARCH, "virus.exe", 10)


def test_add_file_links_research_and_sums_size():
    files = []
    add_file(files, RESEARCH, "data.csv", 100)
    add_file(files, RESEARCH, "report.pdf", 300)
    assert files[0].research.title == "Рост бактерий"
    assert get_total_size(files) == 400


def test_duplicate_name_forbidden_in_same_research():
    files = []
    add_file(files, RESEARCH, "data.csv", 100)
    assert add_file(files, RESEARCH, "DATA.csv", 50) is None
    assert add_file(files, OTHER, "data.csv", 50) is not None


def test_deleted_file_stays_and_frees_name():
    files = []
    file = add_file(files, RESEARCH, "data.csv", 100)
    assert delete_file(files, file.id)
    assert file in files and file.is_deleted
    assert get_research_files(files, RESEARCH) == []
    assert add_file(files, RESEARCH, "data.csv", 120) is not None


def test_large_file():
    assert ResearchFile(1, RESEARCH, "big.zip", 20000, "2026-01-01").is_large()
