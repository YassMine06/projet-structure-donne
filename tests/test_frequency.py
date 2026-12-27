"""Tests unitaires pour Node et FrequencyAnalyzer."""

import pytest

from src.frequency import FrequencyAnalyzer
from src.node import Node


def test_node_leaf_and_internal() -> None:
    leaf = Node(character="a", frequency=5)
    assert leaf.is_leaf() is True
    assert leaf.character == "a"
    assert leaf.frequency == 5

    right = Node(character="b", frequency=3)
    parent = Node(character=None, frequency=8, left=leaf, right=right)
    assert parent.is_leaf() is False
    assert parent.frequency == 8


def test_node_validation() -> None:
    with pytest.raises(ValueError):
        Node(character="a", frequency=-1)
    with pytest.raises(ValueError):
        Node(character="ab", frequency=1)


def test_frequency_course_example() -> None:
    text = "je veux et j’exige d’exquises excuses"
    analyzer = FrequencyAnalyzer()
    freq = analyzer.analyze(text)

    expected = {
        "e": 9,
        " ": 5,
        "s": 4,
        "x": 4,
        "u": 3,
        "i": 2,
        "j": 2,
        "’": 2,
        "c": 1,
        "d": 1,
        "g": 1,
        "q": 1,
        "t": 1,
        "v": 1,
    }
    assert freq == expected
    assert sum(freq.values()) == len(text)


def test_frequency_empty_text() -> None:
    analyzer = FrequencyAnalyzer()
    assert analyzer.analyze("") == {}
    assert analyzer.sort_frequencies({}) == []


def test_frequency_single_repeated_char() -> None:
    analyzer = FrequencyAnalyzer()
    assert analyzer.analyze("aaaaaa") == {"a": 6}


def test_frequency_spaces_tabs_newlines_punctuation_utf8_emojis() -> None:
    text = "Café,\tthé !\n« C’est bon » 🚀🚀"
    analyzer = FrequencyAnalyzer()
    freq = analyzer.analyze(text)

    assert freq[" "] == 5
    assert freq["\t"] == 1
    assert freq["\n"] == 1
    assert freq["é"] == 2
    assert freq["’"] == 1
    assert freq["🚀"] == 2
    assert sum(freq.values()) == len(text)


def test_sort_frequencies_tie_breaker_unicode() -> None:
    analyzer = FrequencyAnalyzer()
    freq = {"b": 2, "a": 2, "c": 5}
    sorted_list = analyzer.sort_frequencies(freq)
    assert sorted_list == [("c", 5), ("a", 2), ("b", 2)]
