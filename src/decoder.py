"""Module de décodage bit à bit par parcours de l'arbre de Huffman."""

from __future__ import annotations

from .node import Node
from .utils import validate_bitstream


class HuffmanDecoder:
    """Décode un flux binaire en texte Unicode à partir de l'arbre de Huffman."""

    def decode(
        self,
        bitstream: str,
        root: Node | None,
        expected_length: int | None = None,
    ) -> str:
        """Reconstruit le texte original en parcourant l'arbre bit à bit.

        Args:
            bitstream: Flux binaire ('0' et '1').
            root: Racine de l'arbre de Huffman.
            expected_length: Nombre de caractères attendus (optionnel, pour validation).

        Returns:
            Texte Unicode décodé.
        """
        validate_bitstream(bitstream)

        if not bitstream:
            if expected_length is not None and expected_length != 0:
                raise ValueError(
                    f"Flux binaire vide alors que {expected_length} caractères sont attendus."
                )
            return ""

        if root is None:
            raise ValueError("Impossible de décoder un flux non vide sans arbre de Huffman.")

        # Cas particulier d'un seul symbole distinct
        if root.is_leaf():
            assert root.character is not None
            if any(bit != "0" for bit in bitstream):
                raise ValueError("Flux binaire invalide pour un arbre à un seul symbole (seul '0' est valide).")
            if expected_length is not None and len(bitstream) != expected_length:
                raise ValueError(
                    f"Incohérence de longueur : {len(bitstream)} bits pour {expected_length} caractères attendus."
                )
            return root.character * len(bitstream)

        decoded_chars: list[str] = []
        current = root

        for bit in bitstream:
            current = current.left if bit == "0" else current.right
            if current is None:
                raise ValueError("Flux binaire corrompu : chemin inexistant dans l'arbre.")
            if current.is_leaf():
                assert current.character is not None
                decoded_chars.append(current.character)
                current = root

        if current is not root:
            raise ValueError("Flux binaire incomplet : bits résiduels en fin de flux.")

        result = "".join(decoded_chars)
        if expected_length is not None and len(result) != expected_length:
            raise ValueError(
                f"Nombre de caractères décodés ({len(result)}) différent de la longueur attendue ({expected_length})."
            )
        return result
