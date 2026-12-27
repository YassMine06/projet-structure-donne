"""Module définissant la structure de nœud pour l'arbre binaire de Huffman."""

from __future__ import annotations

from dataclasses import dataclass


@dataclass
class Node:
    """Représente un nœud (feuille ou nœud interne) dans l'arbre de Huffman.

    Attributs:
        character: Caractère Unicode associé pour une feuille, ou None pour un nœud interne.
        frequency: Poids (nombre d'occurrences ou somme des fréquences des sous-arbres).
        left: Enfant gauche (branche codée '0'), ou None.
        right: Enfant droit (branche codée '1'), ou None.
    """

    character: str | None
    frequency: int
    left: Node | None = None
    right: Node | None = None

    def __post_init__(self) -> None:
        if self.frequency < 0:
            raise ValueError("La fréquence d'un nœud ne peut pas être négative.")
        if self.character is not None and len(self.character) != 1:
            raise ValueError("Un nœud feuille doit contenir exactement un caractère Unicode.")

    def is_leaf(self) -> bool:
        """Retourne True si le nœud est une feuille (aucun enfant)."""
        return self.left is None and self.right is None
