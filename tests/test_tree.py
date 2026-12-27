"""Tests unitaires pour HuffmanTree (construction, déterminisme, cas limites)."""

import pytest

from src.frequency import FrequencyAnalyzer
from src.huffman_tree import HuffmanTree


def _is_prefix_free(codes: dict[str, str]) -> bool:
    code_list = list(codes.values())
    for i, c1 in enumerate(code_list):
        for j, c2 in enumerate(code_list):
            if i != j and c2.startswith(c1):
                return False
    return True


def test_tree_empty() -> None:
    tree = HuffmanTree()
    assert tree.build({}) is None
    assert tree.generate_codes() == {}
    assert tree.get_depth() == 0
    assert tree.count_nodes() == 0


def test_tree_single_symbol() -> None:
    tree = HuffmanTree()
    root = tree.build({"a": 5})
    assert root is not None
    assert root.is_leaf() is True
    assert root.frequency == 5
    codes = tree.generate_codes()
    assert codes == {"a": "0"}
    assert tree.get_depth() == 1
    assert tree.count_nodes() == 1


def test_tree_determinism_with_equal_frequencies() -> None:
    # Même ensemble de fréquences inséré dans deux ordres différents
    freq_a = {"z": 2, "a": 2, "m": 2, "b": 2}
    freq_b = {"b": 2, "m": 2, "a": 2, "z": 2}

    t1 = HuffmanTree()
    t1.build(freq_a)
    c1 = t1.generate_codes()

    t2 = HuffmanTree()
    t2.build(freq_b)
    c2 = t2.generate_codes()

    assert c1 == c2
    assert _is_prefix_free(c1)


def test_tree_course_example_prefix_free_and_node_count() -> None:
    text = "je veux et j’exige d’exquises excuses"
    freq = FrequencyAnalyzer().analyze(text)
    tree = HuffmanTree()
    root = tree.build(freq)
    assert root is not None
    assert root.frequency == len(text)

    codes = tree.generate_codes()
    assert set(codes.keys()) == set(freq.keys())
    assert _is_prefix_free(codes)
    # Un arbre binaire strict à k feuilles possède exactement 2k - 1 nœuds
    assert tree.count_nodes() == 2 * len(freq) - 1
    # Le caractère le plus fréquent ('e': 9) doit avoir un code plus court ou égal aux plus rares
    assert len(codes["e"]) <= len(codes["v"])


def test_tree_invalid_frequency_raises() -> None:
    tree = HuffmanTree()
    with pytest.raises(ValueError):
        tree.build({"a": 0})
    with pytest.raises(ValueError):
        tree.build({"ab": 2})
