"""Point d'entrée en ligne de commande (CLI) pour HUFFMAN LAB."""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

from src.compression import CompressionManager
from src.file_manager import CorruptedHuffmanFileError, FileManager
from src.utils import format_char_display, format_gain, format_ratio


def _cmd_analyze(args: argparse.Namespace) -> int:
    fm = FileManager()
    manager = CompressionManager()

    text = fm.read_text(Path(args.input))
    res = manager.compress_text(text)

    print(f"=== Analyse : {args.input} ===")
    print(f"Caractères totaux    : {res.stats.original_chars}")
    print(f"Caractères distincts : {res.stats.distinct_chars}")
    print(f"Taille UTF-8         : {res.stats.original_bytes} octets ({res.stats.original_bits} bits)")
    print(f"Flux Huffman (théo.) : {res.stats.theoretical_bits} bits")
    print(f"Taux théorique       : {format_ratio(res.stats.theoretical_ratio)}")
    print(f"Gain théorique       : {format_gain(res.stats.theoretical_gain)}")
    print("\nTable des fréquences et codes :")
    for char, freq in manager.analyzer.sort_frequencies(res.frequencies):
        code = res.codes[char]
        print(f"  {format_char_display(char):<22} | freq={freq:<5} | code={code}")
    return 0


def _cmd_compress(args: argparse.Namespace) -> int:
    fm = FileManager()
    manager = CompressionManager()

    input_path = Path(args.input)
    output_path = Path(args.output) if args.output else Path("data/output") / f"{input_path.stem}.huff"

    text = fm.read_text(input_path)
    res = manager.compress_text(text)
    real_bytes = fm.save_compressed(output_path, text, res.frequencies, res.bitstream)
    stats = manager.compute_stats(
        original_text=text,
        bitstream=res.bitstream,
        distinct_chars=len(res.frequencies),
        real_bytes=real_bytes,
    )

    print(f"Compression réussie -> {output_path}")
    print(f"Taille originale (UTF-8) : {stats.original_bytes} octets ({stats.original_bits} bits)")
    print(f"Taille théorique (flux)  : {stats.theoretical_bits} bits | Taux: {format_ratio(stats.theoretical_ratio)} | Gain: {format_gain(stats.theoretical_gain)}")
    print(f"Taille réelle (.huff)    : {stats.real_bytes} octets | Taux: {format_ratio(stats.real_ratio)} | Gain: {format_gain(stats.real_gain)}")
    return 0


def _cmd_decompress(args: argparse.Namespace) -> int:
    fm = FileManager()
    input_path = Path(args.input)
    output_path = Path(args.output) if args.output else Path("data/output") / f"{input_path.stem}_decoded.txt"

    try:
        decoded_text, file_data = fm.decompress_file(input_path)
    except CorruptedHuffmanFileError as exc:
        print(f"Erreur d'intégrité (.huff) : {exc}", file=sys.stderr)
        return 1

    fm.write_text(output_path, decoded_text)
    print(f"Décompression réussie -> {output_path}")
    print(f"Caractères reconstruits : {len(decoded_text)} (CRC32 validé : {file_data.crc32:#010x})")
    return 0


def _cmd_benchmark(args: argparse.Namespace) -> int:
    fm = FileManager()
    manager = CompressionManager()
    text = fm.read_text(Path(args.input))
    timings = manager.benchmark_encoders(text)

    print(f"=== Benchmark Encodeurs : {args.input} ({len(text)} caractères) ===")
    print(f"Encodage optimisé O(n)   : {timings['optimized_seconds'] * 1000:.4f} ms")
    print(f"Encodage naïf O(n*h)     : {timings['naive_seconds'] * 1000:.4f} ms")
    return 0


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="huffman-lab",
        description="HUFFMAN LAB — Compression et décompression de texte par codage de Huffman.",
    )
    subparsers = parser.add_subparsers(dest="command", required=True)

    p_analyze = subparsers.add_parser("analyze", help="Analyser un fichier texte UTF-8.")
    p_analyze.add_argument("input", help="Chemin vers le fichier .txt")
    p_analyze.set_defaults(func=_cmd_analyze)

    p_compress = subparsers.add_parser("compress", help="Compresser un fichier .txt en .huff.")
    p_compress.add_argument("input", help="Chemin vers le fichier .txt")
    p_compress.add_argument("-o", "--output", help="Chemin de sortie .huff")
    p_compress.set_defaults(func=_cmd_compress)

    p_decompress = subparsers.add_parser("decompress", help="Décompresser un fichier .huff en .txt.")
    p_decompress.add_argument("input", help="Chemin vers le fichier .huff")
    p_decompress.add_argument("-o", "--output", help="Chemin de sortie .txt")
    p_decompress.set_defaults(func=_cmd_decompress)

    p_bench = subparsers.add_parser("benchmark", help="Comparer l'encodage optimisé et l'encodage naïf.")
    p_bench.add_argument("input", help="Chemin vers le fichier .txt")
    p_bench.set_defaults(func=_cmd_benchmark)

    return parser


def main(argv: list[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)
    return args.func(args)


if __name__ == "__main__":
    raise SystemExit(main())
