import pytest

from files import add_file, get_total_size, is_extension_allowed, remove_file


def test_extension_check_is_case_insensitive():
    assert is_extension_allowed("Results.CSV")
    assert not is_extension_allowed("virus.exe")


def test_add_file_and_total_size():
    files = []
    add_file(files, 1, "data.csv", 100)
    add_file(files, 1, "report.pdf", 300)
    assert get_total_size(files) == 400


def test_duplicate_name_forbidden_in_same_research():
    files = []
    add_file(files, 1, "data.csv", 100)
    with pytest.raises(ValueError):
        add_file(files, 1, "DATA.csv", 50)
    add_file(files, 2, "data.csv", 50)
    assert len(files) == 2


def test_too_large_file_rejected():
    with pytest.raises(ValueError):
        add_file([], 1, "big.zip", 60000)


def test_remove_file():
    files = []
    file = add_file(files, 1, "data.csv", 100)
    assert remove_file(files, file["id"])
    assert files == []
