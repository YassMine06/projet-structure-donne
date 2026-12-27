"""Module d'encodage de Huffman (version optimisée O(n) et version naïve comparative)."""

from __future__ import annotations

from .node import Node


class HuffmanEncoder:
    """Encode un texte Unicode en flux binaire selon un arbre ou une table de codes."""

    def encode(self, text: str, codes: dict[str, str]) -> str:
        """Encode le texte en O(n) à l'aide de la table de correspondance pré-calculée.

        Args:
            text: Texte Unicode d'origine.
            codes: Table {caractère: code_binaire}.

        Returns:
            Chaîne binaire composée uniquement de '0' et '1'.
        """
        if not text:
            return ""
        if not codes:
            raise ValueError("La table des codes est vide pour un texte non vide.")

        encoded_parts: list[str] = []
        for char in text:
            code = codes.get(char)
            if code is None:
                raise ValueError(f"Caractère absent de la table des codes : {char!r}")
            encoded_parts.append(code)
        return "".join(encoded_parts)

    def encode_naive(self, text: str, root: Node | None) -> str:
        """Encode le texte en recherchant chaque caractère dans l'arbre à chaque occurrence.

        Cette méthode volontairement non optimisée sert de référence comparative
        avec l'encodage amélioré par table de hachage.
        """
        if not text:
            return ""
        if root is None:
            raise ValueError("L'arbre de Huffman est vide pour un texte non vide.")

        if root.is_leaf():
            assert root.character is not None
            for char in text:
                if char != root.character:
                    raise ValueError(f"Caractère absent de l'arbre : {char!r}")
            return "0" * len(text)

        def _find_code(node: Node | None, target: str, prefix: str) -> str | None:
            if node is None:
                return None
            if node.is_leaf():
                return prefix if node.character == target else None
            left_res = _find_code(node.left, target, prefix + "0")
            if left_res is not None:
                return left_res
            return _find_code(node.right, target, prefix + "1")

        encoded_parts: list[str] = []
        for char in text:
            code = _find_code(root, char, "")
            if code is None:
                raise ValueError(f"Caractère absent de l'arbre : {char!r}")
            encoded_parts.append(code)
        return "".join(encoded_parts)
