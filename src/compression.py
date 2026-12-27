"""Orchestration du processus de compression/décompression et calcul des statistiques."""

from __future__ import annotations

import time
from dataclasses import dataclass

from .decoder import HuffmanDecoder
from .encoder import HuffmanEncoder
from .frequency import FrequencyAnalyzer
from .huffman_tree import HuffmanTree
from .node import Node


@dataclass
class CompressionStats:
    """Métriques théoriques et réelles d'une opération de compression."""

    original_chars: int
    distinct_chars: int
    original_bits: int
    original_bytes: int
    theoretical_bits: int
    real_bytes: int | None
    theoretical_ratio: float | None
    theoretical_gain: float | None
    real_ratio: float | None
    real_gain: float | None
    saved_bits: int


@dataclass
class CompressionResult:
    """Résultat complet d'une compression de texte par Huffman."""

    original_text: str
    frequencies: dict[str, int]
    root: Node | None
    codes: dict[str, str]
    bitstream: str
    stats: CompressionStats


class CompressionManager:
    """Façade coordonnant l'analyse, la construction d'arbre, l'encodage et les métriques."""

    def __init__(self) -> None:
        self.analyzer = FrequencyAnalyzer()
        self.tree = HuffmanTree()
        self.encoder = HuffmanEncoder()
        self.decoder = HuffmanDecoder()

    def compress_text(
        self,
        text: str,
        real_bytes: int | None = None,
    ) -> CompressionResult:
        """Exécute la chaîne complète de compression sur un texte Unicode."""
        frequencies = self.analyzer.analyze(text)
        root = self.tree.build(frequencies)
        codes = self.tree.generate_codes()
        bitstream = self.encoder.encode(text, codes)
        stats = self.compute_stats(
            original_text=text,
            bitstream=bitstream,
            distinct_chars=len(frequencies),
            real_bytes=real_bytes,
        )
        return CompressionResult(
            original_text=text,
            frequencies=frequencies,
            root=root,
            codes=codes,
            bitstream=bitstream,
            stats=stats,
        )

    def decompress_bits(
        self,
        bitstream: str,
        root: Node | None,
        expected_length: int | None = None,
    ) -> str:
        """Décode un flux binaire à l'aide de l'arbre fourni."""
        return self.decoder.decode(bitstream, root, expected_length=expected_length)

    def compute_stats(
        self,
        original_text: str,
        bitstream: str,
        distinct_chars: int,
        real_bytes: int | None = None,
    ) -> CompressionStats:
        """Calcule les tailles, taux de compression et gains (théoriques et réels)."""
        original_bytes = len(original_text.encode("utf-8"))
        original_bits = original_bytes * 8
        theoretical_bits = len(bitstream)
        saved_bits = original_bits - theoretical_bits

        if original_bits == 0:
            theoretical_ratio: float | None = None
            theoretical_gain: float | None = None
            real_ratio: float | None = None
            real_gain: float | None = None
        else:
            theoretical_ratio = theoretical_bits / original_bits
            theoretical_gain = 1.0 - theoretical_ratio
            if real_bytes is not None:
                real_ratio = (real_bytes * 8) / original_bits
                real_gain = 1.0 - real_ratio
            else:
                real_ratio = None
                real_gain = None

        return CompressionStats(
            original_chars=len(original_text),
            distinct_chars=distinct_chars,
            original_bits=original_bits,
            original_bytes=original_bytes,
            theoretical_bits=theoretical_bits,
            real_bytes=real_bytes,
            theoretical_ratio=theoretical_ratio,
            theoretical_gain=theoretical_gain,
            real_ratio=real_ratio,
            real_gain=real_gain,
            saved_bits=saved_bits,
        )

    def benchmark_encoders(self, text: str) -> dict[str, float]:
        """Compare le temps d'exécution entre encodage optimisé et encodage naïf."""
        frequencies = self.analyzer.analyze(text)
        root = self.tree.build(frequencies)
        codes = self.tree.generate_codes()

        t0 = time.perf_counter()
        fast_bits = self.encoder.encode(text, codes)
        fast_time = time.perf_counter() - t0

        t1 = time.perf_counter()
        naive_bits = self.encoder.encode_naive(text, root)
        naive_time = time.perf_counter() - t1

        if fast_bits != naive_bits:
            raise AssertionError("Les deux encodeurs ont produit des flux différents.")

        return {
            "optimized_seconds": fast_time,
            "naive_seconds": naive_time,
        }
