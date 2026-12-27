"""Gestion des fichiers texte UTF-8, du format binaire .huff v1 et de l'historique."""

from __future__ import annotations

import json
import struct
import zlib
from dataclasses import dataclass
from pathlib import Path

from .decoder import HuffmanDecoder
from .frequency import FrequencyAnalyzer
from .huffman_tree import HuffmanTree
from .utils import validate_bitstream, validate_uint32, validate_uint64


class CorruptedHuffmanFileError(ValueError):
    """Exception levée lorsqu'un fichier .huff est invalide ou corrompu."""


@dataclass
class DecodedFileData:
    """Données extraites et validées depuis un fichier binaire .huff."""

    frequencies: dict[str, int]
    bitstream: str
    original_char_count: int
    bitstream_length: int
    crc32: int
    real_bytes: int


class FileManager:
    """Gère la lecture/écriture de fichiers texte, binaires .huff v1 et l'historique."""

    MAGIC: bytes = b"HUFF"
    FORMAT_VERSION: int = 1
    FLAGS_DEFAULT: int = 0
    HEADER_FORMAT: str = ">4sBBIQBII"
    HEADER_SIZE: int = struct.calcsize(HEADER_FORMAT)  # 27 octets

    def __init__(self, history_path: Path | None = None) -> None:
        self.history_path = history_path or Path("data/output/history.json")

    def read_text(self, path: Path) -> str:
        """Lit un fichier texte encodé en UTF-8."""
        return Path(path).read_text(encoding="utf-8")

    def write_text(self, path: Path, content: str) -> None:
        """Écrit un texte dans un fichier encodé en UTF-8."""
        target = Path(path)
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text(content, encoding="utf-8")

    def save_compressed(
        self,
        path: Path,
        original_text: str,
        frequencies: dict[str, int],
        bitstream: str,
    ) -> int:
        """Sérialise les métadonnées et le flux compressé au format .huff v1.

        Returns:
            Taille réelle du fichier écrit sur disque en octets.
        """
        validate_bitstream(bitstream)

        original_char_count = len(original_text)
        bitstream_length = len(bitstream)
        symbol_count = len(frequencies)

        validate_uint32(original_char_count, "OriginalCharCount")
        validate_uint64(bitstream_length, "BitstreamLength")
        validate_uint32(symbol_count, "SymbolCount")

        if original_char_count == 0:
            if symbol_count != 0 or bitstream_length != 0:
                raise ValueError("Un texte vide doit avoir une table et un flux vides.")
            crc32_val = 0
        else:
            if symbol_count == 0:
                raise ValueError("Un texte non vide doit contenir au moins un symbole.")
            total_freq = 0
            for char, freq in frequencies.items():
                if not isinstance(char, str) or len(char) != 1:
                    raise ValueError(f"Symbole invalide : {char!r}")
                if freq <= 0:
                    raise ValueError(f"Fréquence non positive pour {char!r}: {freq}")
                validate_uint32(freq, f"Frequency[{char!r}]")
                total_freq += freq
            if total_freq != original_char_count:
                raise ValueError(
                    f"Somme des fréquences ({total_freq}) != OriginalCharCount ({original_char_count})."
                )
            crc32_val = zlib.crc32(original_text.encode("utf-8")) & 0xFFFFFFFF

        padding_bits = (8 - (bitstream_length % 8)) % 8

        chunks: list[bytes] = [
            struct.pack(
                self.HEADER_FORMAT,
                self.MAGIC,
                self.FORMAT_VERSION,
                self.FLAGS_DEFAULT,
                original_char_count,
                bitstream_length,
                padding_bits,
                crc32_val,
                symbol_count,
            )
        ]

        # Table des fréquences triée par ordre Unicode croissant
        for char, freq in sorted(frequencies.items(), key=lambda item: ord(item[0])):
            char_bytes = char.encode("utf-8")
            chunks.append(struct.pack(">B", len(char_bytes)))
            chunks.append(char_bytes)
            chunks.append(struct.pack(">I", freq))

        # Empaquetage MSB-first avec bits de padding nuls
        if bitstream_length > 0:
            padded_bits = bitstream + ("0" * padding_bits)
            payload = bytes(
                int(padded_bits[i : i + 8], 2) for i in range(0, len(padded_bits), 8)
            )
            chunks.append(payload)

        target = Path(path)
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_bytes(b"".join(chunks))
        return target.stat().st_size

    def load_compressed(self, path: Path) -> DecodedFileData:
        """Lit et valide intégralement un fichier binaire .huff v1."""
        source = Path(path)
        if not source.exists():
            raise FileNotFoundError(f"Fichier introuvable : {source}")

        data = source.read_bytes()
        if len(data) < self.HEADER_SIZE:
            raise CorruptedHuffmanFileError(
                f"En-tête .huff incomplet ({len(data)} octets < {self.HEADER_SIZE})."
            )

        (
            magic,
            version,
            flags,
            original_char_count,
            bitstream_length,
            padding_bits,
            crc32_val,
            symbol_count,
        ) = struct.unpack(self.HEADER_FORMAT, data[: self.HEADER_SIZE])

        if magic != self.MAGIC:
            raise CorruptedHuffmanFileError(f"Signature magique invalide : {magic!r}.")
        if version != self.FORMAT_VERSION:
            raise CorruptedHuffmanFileError(f"Version .huff non supportée : {version}.")
        if flags != self.FLAGS_DEFAULT:
            raise CorruptedHuffmanFileError(f"Champ Flags invalide pour v1 : {flags}.")
        if padding_bits > 7:
            raise CorruptedHuffmanFileError(f"PaddingBits invalide : {padding_bits}.")

        expected_padding = (8 - (bitstream_length % 8)) % 8
        if padding_bits != expected_padding:
            raise CorruptedHuffmanFileError(
                f"PaddingBits ({padding_bits}) incohérent avec BitstreamLength ({bitstream_length})."
            )

        offset = self.HEADER_SIZE
        frequencies: dict[str, int] = {}

        for _ in range(symbol_count):
            if offset >= len(data):
                raise CorruptedHuffmanFileError("Table des fréquences tronquée.")
            char_byte_len = data[offset]
            offset += 1
            if char_byte_len < 1 or char_byte_len > 4:
                raise CorruptedHuffmanFileError(
                    f"Longueur UTF-8 invalide dans la table : {char_byte_len}."
                )
            if offset + char_byte_len + 4 > len(data):
                raise CorruptedHuffmanFileError("Entrée de table des fréquences tronquée.")

            raw_char = data[offset : offset + char_byte_len]
            offset += char_byte_len
            try:
                char = raw_char.decode("utf-8", errors="strict")
            except UnicodeDecodeError as exc:
                raise CorruptedHuffmanFileError("Séquence UTF-8 invalide dans la table.") from exc

            if len(char) != 1:
                raise CorruptedHuffmanFileError(
                    f"CharBytes doit représenter exactement un caractère Unicode (obtenu {len(char)})."
                )
            if char in frequencies:
                raise CorruptedHuffmanFileError(f"Symbole dupliqué dans la table : {char!r}.")

            (freq,) = struct.unpack(">I", data[offset : offset + 4])
            offset += 4
            if freq == 0:
                raise CorruptedHuffmanFileError(f"Fréquence nulle interdite pour {char!r}.")
            frequencies[char] = freq

        # Cohérence métadonnées vide vs non vide
        if original_char_count == 0:
            if not (symbol_count == 0 and bitstream_length == 0 and padding_bits == 0 and crc32_val == 0):
                raise CorruptedHuffmanFileError(
                    "Métadonnées incohérentes pour un fichier vide."
                )
        else:
            if symbol_count < 1:
                raise CorruptedHuffmanFileError(
                    "Un fichier non vide doit avoir SymbolCount >= 1."
                )
            if sum(frequencies.values()) != original_char_count:
                raise CorruptedHuffmanFileError(
                    "La somme des fréquences ne correspond pas à OriginalCharCount."
                )

        expected_payload_bytes = (bitstream_length + 7) // 8
        remaining_bytes = len(data) - offset
        if remaining_bytes != expected_payload_bytes:
            raise CorruptedHuffmanFileError(
                f"Taille du payload invalide : {remaining_bytes} octets au lieu de {expected_payload_bytes}."
            )

        payload = data[offset:]
        if padding_bits > 0 and expected_payload_bytes > 0:
            mask = (1 << padding_bits) - 1
            if (payload[-1] & mask) != 0:
                raise CorruptedHuffmanFileError("Bits de padding non nuls détectés.")

        if bitstream_length == 0:
            bitstream = ""
        else:
            bit_parts = [f"{byte:08b}" for byte in payload]
            bitstream = "".join(bit_parts)[:bitstream_length]

        return DecodedFileData(
            frequencies=frequencies,
            bitstream=bitstream,
            original_char_count=original_char_count,
            bitstream_length=bitstream_length,
            crc32=crc32_val,
            real_bytes=len(data),
        )

    def decompress_file(self, path: Path) -> tuple[str, DecodedFileData]:
        """Charge, décode et vérifie intégralement un fichier .huff (fréquences + CRC32)."""
        file_data = self.load_compressed(path)

        tree = HuffmanTree()
        root = tree.build(file_data.frequencies)
        decoder = HuffmanDecoder()
        try:
            decoded_text = decoder.decode(
                file_data.bitstream,
                root,
                expected_length=file_data.original_char_count,
            )
        except ValueError as exc:
            raise CorruptedHuffmanFileError(f"Échec du décodage : {exc}") from exc

        decoded_freq = FrequencyAnalyzer().analyze(decoded_text)
        if decoded_freq != file_data.frequencies:
            raise CorruptedHuffmanFileError(
                "Les fréquences du texte décodé ne correspondent pas à la table."
            )

        computed_crc = (
            zlib.crc32(decoded_text.encode("utf-8")) & 0xFFFFFFFF
            if file_data.original_char_count > 0
            else 0
        )
        if computed_crc != file_data.crc32:
            raise CorruptedHuffmanFileError(
                f"Erreur d'intégrité CRC32 (attendu {file_data.crc32:#x}, obtenu {computed_crc:#x})."
            )

        return decoded_text, file_data

    def append_history(self, entry: dict) -> None:
        """Ajoute une opération à l'historique JSON."""
        history = self.load_history()
        history.insert(0, entry)
        self.history_path.parent.mkdir(parents=True, exist_ok=True)
        self.history_path.write_text(
            json.dumps(history[:100], ensure_ascii=False, indent=2),
            encoding="utf-8",
        )

    def load_history(self) -> list[dict]:
        """Charge l'historique des opérations depuis le fichier JSON."""
        if not self.history_path.exists():
            return []
        try:
            data = json.loads(self.history_path.read_text(encoding="utf-8"))
            return data if isinstance(data, list) else []
        except (json.JSONDecodeError, OSError):
            return []
