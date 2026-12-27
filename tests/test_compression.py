"""Tests unitaires pour CompressionManager et CompressionStats."""

import pytest

from src.compression import CompressionManager
from src.utils import format_gain, format_ratio


def test_compression_empty_text_returns_none_ratios() -> None:
    manager = CompressionManager()
    res = manager.compress_text("")
    assert res.bitstream == ""
    assert res.frequencies == {}
    assert res.root is None
    assert res.codes == {}
    assert res.stats.original_chars == 0
    assert res.stats.original_bits == 0
    assert res.stats.theoretical_bits == 0
    assert res.stats.theoretical_ratio is None
    assert res.stats.theoretical_gain is None
    assert res.stats.real_ratio is None
    assert res.stats.real_gain is None
    assert format_ratio(res.stats.theoretical_ratio) == "N/A"
    assert format_gain(res.stats.theoretical_gain) == "N/A"


def test_compression_course_example_stats_and_roundtrip() -> None:
    text = "je veux et j’exige d’exquises excuses"
    manager = CompressionManager()
    res = manager.compress_text(text)

    assert res.stats.original_chars == len(text)
    assert res.stats.distinct_chars == len(res.frequencies)
    assert res.stats.original_bytes == len(text.encode("utf-8"))
    assert res.stats.original_bits == res.stats.original_bytes * 8
    assert res.stats.theoretical_bits == len(res.bitstream)
    assert res.stats.theoretical_ratio == pytest.approx(
        res.stats.theoretical_bits / res.stats.original_bits
    )
    assert res.stats.theoretical_gain == pytest.approx(1.0 - res.stats.theoretical_ratio)
    assert res.stats.real_bytes is None
    assert res.stats.real_ratio is None

    decoded = manager.decompress_bits(
        res.bitstream,
        res.root,
        expected_length=res.stats.original_chars,
    )
    assert decoded == text


def test_compression_with_real_bytes_stats() -> None:
    text = "aaaaabbbbbcccccdddddeeeee" * 10
    manager = CompressionManager()
    res = manager.compress_text(text, real_bytes=120)

    assert res.stats.real_bytes == 120
    assert res.stats.real_ratio == pytest.approx((120 * 8) / res.stats.original_bits)
    assert res.stats.real_gain == pytest.approx(1.0 - res.stats.real_ratio)


def test_benchmark_encoders() -> None:
    text = ("Algorithme de Huffman et structures de données à l'ENSET. " * 20)
    manager = CompressionManager()
    timings = manager.benchmark_encoders(text)
    assert timings["optimized_seconds"] >= 0.0
    assert timings["naive_seconds"] >= 0.0
