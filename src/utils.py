"""Fonctions utilitaires et constantes de validation pour HUFFMAN LAB."""

from __future__ import annotations

MAX_UINT32: int = (1 << 32) - 1  # 4_294_967_295
MAX_UINT64: int = (1 << 64) - 1


def validate_uint32(value: int, field_name: str) -> None:
    """Vérifie qu'un entier tient dans un uint32 non signé [0, 2^32 - 1]."""
    if not isinstance(value, int) or isinstance(value, bool):
        raise TypeError(f"{field_name} doit être un entier.")
    if value < 0 or value > MAX_UINT32:
        raise ValueError(
            f"{field_name}={value} dépasse la limite uint32 [0, {MAX_UINT32}]."
        )


def validate_uint64(value: int, field_name: str) -> None:
    """Vérifie qu'un entier tient dans un uint64 non signé [0, 2^64 - 1]."""
    if not isinstance(value, int) or isinstance(value, bool):
        raise TypeError(f"{field_name} doit être un entier.")
    if value < 0 or value > MAX_UINT64:
        raise ValueError(
            f"{field_name}={value} dépasse la limite uint64 [0, {MAX_UINT64}]."
        )


def validate_bitstream(bitstream: str) -> None:
    """Vérifie qu'une chaîne ne contient que des caractères '0' et '1'."""
    if not isinstance(bitstream, str):
        raise TypeError("Le flux binaire doit être une chaîne de caractères.")
    if any(bit not in ("0", "1") for bit in bitstream):
        raise ValueError("Le flux binaire contient des caractères invalides (seuls '0' et '1' sont autorisés).")


def format_ratio(ratio: float | None) -> str:
    """Formate un ratio de compression en pourcentage ou 'N/A' si indéfini."""
    if ratio is None:
        return "N/A"
    return f"{ratio * 100:.2f} %"


def format_gain(gain: float | None) -> str:
    """Formate un gain de compression en pourcentage ou 'N/A' si indéfini."""
    if gain is None:
        return "N/A"
    return f"{gain * 100:.2f} %"


def format_char_display(char: str) -> str:
    """Retourne une représentation lisible d'un caractère (espaces, retours à la ligne, etc.)."""
    mapping = {
        " ": "␣ (espace)",
        "\n": "\\n (saut de ligne)",
        "\r": "\\r (retour chariot)",
        "\t": "\\t (tabulation)",
    }
    return mapping.get(char, char)
