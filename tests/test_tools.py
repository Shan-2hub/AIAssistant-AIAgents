import pytest
from tools import calculator, read_file, word_count

def test_calculator_power():
    assert calculator("2**10") == "1024"

def test_calculator_rejects_import():
    with pytest.raises((ValueError, TypeError)):
        calculator("__import__('os')")

def test_word_count():
    assert word_count("one two three") == "3"

def test_read_file_workspace():
    assert "Project deadline" in read_file("notes.txt")
