"""Tests unitaires pour HuffmanDecoder."""

import pytest

from src.decoder import HuffmanDecoder
from src.encoder import HuffmanEncoder
from src.frequency import FrequencyAnalyzer
from src.huffman_tree import HuffmanTree


@pytest.mark.parametrize(
    "text",
    [
        "hello world",
        "je veux et j’exige d’exquises excuses",
        "   \t\n  \r\n  ",
        "Ponctuation : « oui ! », dit-il… C’est vrai ?",
        "Accents et emojis : éèêàùçœ 🚀🔥✨",
        "",
        "aaaaaaa",
        "abcd" * 500,
    ],
)
def test_decode_roundtrip_all_cases(text: str) -> None:
    freq = FrequencyAnalyzer().analyze(text)
    tree = HuffmanTree()
    root = tree.build(freq)
    codes = tree.generate_codes()

    bitstream = HuffmanEncoder().encode(text, codes)
    decoded = HuffmanDecoder().decode(bitstream, root, expected_length=len(text))
    assert decoded == text


def test_decode_invalid_bitstream_characters() -> None:
    tree = HuffmanTree()
    root = tree.build({"a": 2, "b": 1})
    with pytest.raises(ValueError):
        HuffmanDecoder().decode("012", root)


def test_decode_incomplete_bitstream() -> None:
    tree = HuffmanTree()
    root = tree.build({"a": 3, "b": 2, "c": 1})
    codes = tree.generate_codes()
    # Un préfixe strict d'un code de longueur >= 2 doit échouer
    long_code = max(codes.values(), key=len)
    if len(long_code) >= 2:
        with pytest.raises(ValueError):
            HuffmanDecoder().decode(long_code[:-1], root)


def test_decode_single_symbol_invalid_bits_or_length() -> None:
    tree = HuffmanTree()
    root = tree.build({"a": 3})
    decoder = HuffmanDecoder()
    with pytest.raises(ValueError):
        decoder.decode("010", root, expected_length=3)
    with pytest.raises(ValueError):
        decoder.decode("00", root, expected_length=3)
