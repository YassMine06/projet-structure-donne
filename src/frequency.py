"""Module d'analyse des fréquences de caractères Unicode."""

from __future__ import annotations


class FrequencyAnalyzer:
    """Analyse la distribution des caractères d'un texte Unicode."""

    def analyze(self, text: str) -> dict[str, int]:
        """Compte les occurrences de chaque caractère distinct dans le texte.

        Args:
            text: Chaîne de caractères Unicode à analyser.

        Returns:
            Dictionnaire associant chaque caractère à sa fréquence d'apparition.
        """
        if not isinstance(text, str):
            raise TypeError("Le texte à analyser doit être une chaîne de caractères (str).")

        frequencies: dict[str, int] = {}
        for char in text:
            frequencies[char] = frequencies.get(char, 0) + 1
        return frequencies

    def sort_frequencies(self, frequencies: dict[str, int]) -> list[tuple[str, int]]:
        """Trie les fréquences par fréquence décroissante puis ordre Unicode croissant.

        Args:
            frequencies: Dictionnaire {caractère: fréquence}.

        Returns:
            Liste de tuples (caractère, fréquence) triée.
        """
        return sorted(frequencies.items(), key=lambda item: (-item[1], ord(item[0])))
