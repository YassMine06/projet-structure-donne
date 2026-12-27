"""Tests unitaires pour FileManager, le format .huff v1 et la détection de corruption."""

import struct
from pathlib import Path

import pytest

from src.compression import CompressionManager
from src.file_manager import CorruptedHuffmanFileError, FileManager


def _compress_to_file(tmp_path: Path, text: str, filename: str = "sample.huff") -> tuple[Path, int]:
    manager = CompressionManager()
    fm = FileManager()
    res = manager.compress_text(text)
    out_path = tmp_path / filename
    real_bytes = fm.save_compressed(out_path, text, res.frequencies, res.bitstream)
    return out_path, real_bytes


@pytest.mark.parametrize(
    "text",
    [
        "hello world",
        "je veux et j’exige d’exquises excuses",
        "   \t\n  \r\n  ",
        "Ponctuation : « oui ! », dit-il… C’est vrai ?",
        "Accents et emojis : éèêàùçœ 🚀🔥✨",
        "",
        "aaaaaaaaaaaa",
        "Le codage de Huffman sans perte.\n" * 200,
    ],
)
def test_huff_roundtrip_all_cases(tmp_path: Path, text: str) -> None:
    huff_path, real_bytes = _compress_to_file(tmp_path, text)
    assert real_bytes == huff_path.stat().st_size

    fm = FileManager()
    decoded_text, file_data = fm.decompress_file(huff_path)
    assert decoded_text == text
    assert file_data.original_char_count == len(text)
    assert file_data.real_bytes == real_bytes


def test_huff_corrupted_magic_version_flags(tmp_path: Path) -> None:
    huff_path, _ = _compress_to_file(tmp_path, "bonjour")
    raw = bytearray(huff_path.read_bytes())
    fm = FileManager()

    # Mauvais magic
    bad_magic = bytearray(raw)
    bad_magic[0:4] = b"NOPE"
    p1 = tmp_path / "bad_magic.huff"
    p1.write_bytes(bad_magic)
    with pytest.raises(CorruptedHuffmanFileError):
        fm.decompress_file(p1)

    # Mauvaise version
    bad_ver = bytearray(raw)
    bad_ver[4] = 2
    p2 = tmp_path / "bad_ver.huff"
    p2.write_bytes(bad_ver)
    with pytest.raises(CorruptedHuffmanFileError):
        fm.decompress_file(p2)

    # Flags != 0
    bad_flags = bytearray(raw)
    bad_flags[5] = 1
    p3 = tmp_path / "bad_flags.huff"
    p3.write_bytes(bad_flags)
    with pytest.raises(CorruptedHuffmanFileError):
        fm.decompress_file(p3)


def test_huff_truncated_file(tmp_path: Path) -> None:
    huff_path, _ = _compress_to_file(tmp_path, "bonjour les amis")
    raw = huff_path.read_bytes()
    fm = FileManager()

    # En-tête tronqué
    p1 = tmp_path / "trunc_header.huff"
    p1.write_bytes(raw[:10])
    with pytest.raises(CorruptedHuffmanFileError):
        fm.decompress_file(p1)

    # Payload tronqué
    p2 = tmp_path / "trunc_payload.huff"
    p2.write_bytes(raw[:-1])
    with pytest.raises(CorruptedHuffmanFileError):
        fm.decompress_file(p2)


def test_huff_extra_trailing_bytes(tmp_path: Path) -> None:
    huff_path, _ = _compress_to_file(tmp_path, "bonjour")
    raw = huff_path.read_bytes() + b"\x00"
    p = tmp_path / "extra.huff"
    p.write_bytes(raw)

    with pytest.raises(CorruptedHuffmanFileError):
        FileManager().decompress_file(p)


def test_huff_non_zero_padding_bits(tmp_path: Path) -> None:
    # "aaaaaaa" -> 7 bits '0' -> padding_bits = 1 (bit de poids faible du dernier octet)
    huff_path, _ = _compress_to_file(tmp_path, "aaaaaaa")
    raw = bytearray(huff_path.read_bytes())
    raw[-1] |= 0x01  # Met le bit de padding à 1
    p = tmp_path / "bad_pad.huff"
    p.write_bytes(raw)

    with pytest.raises(CorruptedHuffmanFileError):
        FileManager().decompress_file(p)


def test_huff_bad_crc32(tmp_path: Path) -> None:
    huff_path, _ = _compress_to_file(tmp_path, "bonjour ENSET")
    raw = bytearray(huff_path.read_bytes())
    # CRC32 se trouve aux octets 19..23 (4+1+1+4+8+1 = 19)
    raw[19] ^= 0xFF
    p = tmp_path / "bad_crc.huff"
    p.write_bytes(raw)

    with pytest.raises(CorruptedHuffmanFileError):
        FileManager().decompress_file(p)


def test_huff_invalid_frequency_table_sum(tmp_path: Path) -> None:
    huff_path, _ = _compress_to_file(tmp_path, "ab")
    raw = bytearray(huff_path.read_bytes())
    # Modifier OriginalCharCount (octets 6..10) de 2 à 99
    raw[6:10] = struct.pack(">I", 99)
    p = tmp_path / "bad_sum.huff"
    p.write_bytes(raw)

    with pytest.raises(CorruptedHuffmanFileError):
        FileManager().decompress_file(p)


def test_huff_single_symbol_tampered_bit(tmp_path: Path) -> None:
    # "aa" -> 2 bits '00', padding_bits = 6
    huff_path, _ = _compress_to_file(tmp_path, "aa")
    raw = bytearray(huff_path.read_bytes())
    # Met le 2e bit utile (bit 6 du dernier octet) à 1 -> "01" au lieu de "00"
    raw[-1] |= 0x40
    p = tmp_path / "bad_single.huff"
    p.write_bytes(raw)

    with pytest.raises(CorruptedHuffmanFileError):
        FileManager().decompress_file(p)
