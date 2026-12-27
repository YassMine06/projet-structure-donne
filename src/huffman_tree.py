"""Module de construction déterministe de l'arbre binaire de Huffman via heapq."""

from __future__ import annotations

import heapq

from .node import Node


class HuffmanTree:
    """Construit l'arbre de Huffman et génère la table des codes préfixes."""

    def __init__(self) -> None:
        self.root: Node | None = None
        self.codes: dict[str, str] = {}

    def build(self, frequencies: dict[str, int]) -> Node | None:
        """Construit l'arbre de Huffman de manière déterministe à partir des fréquences.

        Les symboles sont d'abord triés par ordre Unicode croissant, puis insérés
        dans une min-heap (heapq) sous la forme (frequency, order_id, node).

        Args:
            frequencies: Dictionnaire {caractère: fréquence (> 0)}.

        Returns:
            La racine de l'arbre construit, ou None si le dictionnaire est vide.
        """
        self.codes = {}
        if not frequencies:
            self.root = None
            return None

        heap: list[tuple[int, int, Node]] = []
        order_id = 0

        for char, freq in frequencies.items():
            if not isinstance(char, str) or len(char) != 1:
                raise ValueError(f"Symbole invalide dans la table des fréquences: {char!r}")
            if freq <= 0:
                raise ValueError(f"La fréquence du symbole {char!r} doit être strictement positive.")

        # Tri explicite par ordre Unicode croissant pour garantir le déterminisme
        for char, freq in sorted(frequencies.items(), key=lambda item: ord(item[0])):
            leaf = Node(character=char, frequency=freq)
            heapq.heappush(heap, (freq, order_id, leaf))
            order_id += 1

        while len(heap) > 1:
            freq1, _, left_node = heapq.heappop(heap)
            freq2, _, right_node = heapq.heappop(heap)
            parent = Node(
                character=None,
                frequency=freq1 + freq2,
                left=left_node,
                right=right_node,
            )
            heapq.heappush(heap, (parent.frequency, order_id, parent))
            order_id += 1

        _, _, self.root = heapq.heappop(heap)
        return self.root

    def generate_codes(self) -> dict[str, str]:
        """Génère la table de correspondance {caractère: code_binaire} par parcours DFS.

        Convention : '0' à gauche, '1' à droite.
        Cas particulier d'un seul symbole : le code attribué est '0'.
        """
        if self.root is None:
            self.codes = {}
            return {}

        codes: dict[str, str] = {}
        if self.root.is_leaf():
            assert self.root.character is not None
            codes[self.root.character] = "0"
            self.codes = codes
            return self.codes

        def _dfs(node: Node, prefix: str) -> None:
            if node.is_leaf():
                assert node.character is not None
                codes[node.character] = prefix
                return
            if node.left is not None:
                _dfs(node.left, prefix + "0")
            if node.right is not None:
                _dfs(node.right, prefix + "1")

        _dfs(self.root, "")
        self.codes = codes
        return self.codes

    def get_depth(self) -> int:
        """Retourne la profondeur maximale de l'arbre (0 si vide)."""

        def _depth(node: Node | None) -> int:
            if node is None:
                return 0
            return 1 + max(_depth(node.left), _depth(node.right))

        return _depth(self.root)

    def count_nodes(self) -> int:
        """Retourne le nombre total de nœuds (internes + feuilles) de l'arbre."""

        def _count(node: Node | None) -> int:
            if node is None:
                return 0
            return 1 + _count(node.left) + _count(node.right)

        return _count(self.root)
