"""Tests unitaires pour HuffmanEncoder (optimisé et naïf)."""

import pytest

from src.encoder import HuffmanEncoder
from src.frequency import FrequencyAnalyzer
from src.huffman_tree import HuffmanTree


def test_encode_empty() -> None:
    encoder = HuffmanEncoder()
    assert encoder.encode("", {}) == ""
    assert encoder.encode_naive("", None) == ""


def test_encode_single_symbol() -> None:
    tree = HuffmanTree()
    root = tree.build({"x": 4})
    codes = tree.generate_codes()
    encoder = HuffmanEncoder()

    assert encoder.encode("xxxx", codes) == "0000"
    assert encoder.encode_naive("xxxx", root) == "0000"


def test_encode_optimized_matches_naive() -> None:
    texts = [
        "hello world",
        "je veux et j’exige d’exquises excuses",
        "Accents éàçùœ\t\n🚀!",
    ]
    analyzer = FrequencyAnalyzer()
    encoder = HuffmanEncoder()

    for text in texts:
        freq = analyzer.analyze(text)
        tree = HuffmanTree()
        root = tree.build(freq)
        codes = tree.generate_codes()

        fast_bits = encoder.encode(text, codes)
        naive_bits = encoder.encode_naive(text, root)
        assert fast_bits == naive_bits


def test_encode_missing_symbol_raises() -> None:
    encoder = HuffmanEncoder()
    with pytest.raises(ValueError):
        encoder.encode("ab", {"a": "0"})
