"""Fonctions auxiliaires de session, cache et génération Graphviz pour l'interface."""

from __future__ import annotations

from datetime import datetime
from pathlib import Path

import graphviz
import streamlit as st

from src.compression import CompressionManager, CompressionResult
from src.file_manager import FileManager
from src.node import Node
from src.utils import format_char_display

DEFAULT_SAMPLE_TEXT = "je veux et j’exige d’exquises excuses"


def get_manager() -> CompressionManager:
    """Retourne une instance partagée de CompressionManager."""
    if "compression_manager" not in st.session_state:
        st.session_state.compression_manager = CompressionManager()
    return st.session_state.compression_manager


def get_file_manager() -> FileManager:
    """Retourne une instance partagée de FileManager."""
    if "file_manager" not in st.session_state:
        st.session_state.file_manager = FileManager()
    return st.session_state.file_manager


def init_session_state() -> None:
    """Initialise les clés de session nécessaires aux 7 pages."""
    if "active_text" not in st.session_state:
        st.session_state.active_text = DEFAULT_SAMPLE_TEXT
    if "active_source_name" not in st.session_state:
        st.session_state.active_source_name = "exemple_cours.txt"
    if "current_page" not in st.session_state:
        st.session_state.current_page = "Dashboard"
    if "last_result" not in st.session_state:
        st.session_state.last_result = None
    if "last_huff_bytes" not in st.session_state:
        st.session_state.last_huff_bytes = None
    if "session_history" not in st.session_state:
        st.session_state.session_history = get_file_manager().load_history()


def run_compression_on_active_text(real_bytes: int | None = None) -> CompressionResult:
    """Exécute le moteur Huffman sur le texte actif et met à jour la session."""
    manager = get_manager()
    result = manager.compress_text(st.session_state.active_text, real_bytes=real_bytes)
    st.session_state.last_result = result
    return result


def record_operation(
    operation: str,
    filename: str,
    original_bytes: int,
    compressed_bytes: int | None,
    status: str,
    details: str = "",
) -> None:
    """Enregistre une opération réelle dans l'historique de session et sur disque."""
    entry = {
        "date": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
        "operation": operation,
        "filename": filename,
        "original_bytes": original_bytes,
        "compressed_bytes": compressed_bytes,
        "status": status,
        "details": details,
    }
    st.session_state.session_history.insert(0, entry)
    get_file_manager().append_history(entry)


def _escape_dot_label(text: str) -> str:
    return text.replace("\\", "\\\\").replace('"', '\\"').replace("\n", "\\n")


def build_huffman_digraph(
    root: Node | None,
    highlight_code: str | None = None,
) -> graphviz.Digraph | None:
    """Construit un objet graphviz.Digraph à partir de l'arbre de Huffman réel."""
    if root is None:
        return None

    dot = graphviz.Digraph(
        name="HuffmanTree",
        graph_attr={
            "bgcolor": "transparent",
            "rankdir": "TB",
            "splines": "true",
            "nodesep": "0.35",
            "ranksep": "0.55",
        },
        node_attr={"fontname": "Segoe UI, Arial", "fontsize": "11"},
        edge_attr={"fontname": "Consolas, monospace", "fontsize": "10"},
    )

    counter = 0

    def _add_node(node: Node, prefix: str) -> str:
        nonlocal counter
        node_id = f"n{counter}"
        counter += 1

        on_highlight_path = (
            highlight_code is not None
            and highlight_code.startswith(prefix)
        )

        if node.is_leaf():
            assert node.character is not None
            char_disp = _escape_dot_label(format_char_display(node.character))
            code_disp = prefix if prefix else "0"
            label = f"{char_disp}\\nfreq: {node.frequency}\\ncode: {code_disp}"
            fill = "#16A34A" if on_highlight_path else "#1E3A8A"
            border = "#22D3EE" if on_highlight_path else "#3B82F6"
            dot.node(
                node_id,
                label=label,
                shape="box",
                style="rounded,filled",
                fillcolor=fill,
                color=border,
                fontcolor="#F8FAFC",
                penwidth="2.0" if on_highlight_path else "1.2",
            )
        else:
            label = f"Σ = {node.frequency}"
            fill = "#2563EB" if on_highlight_path else "#1E293B"
            border = "#22D3EE" if on_highlight_path else "#64748B"
            dot.node(
                node_id,
                label=label,
                shape="circle",
                style="filled",
                fillcolor=fill,
                color=border,
                fontcolor="#F8FAFC",
                penwidth="2.0" if on_highlight_path else "1.2",
            )

            if node.left is not None:
                left_id = _add_node(node.left, prefix + "0")
                edge_hl = highlight_code is not None and highlight_code.startswith(prefix + "0")
                dot.edge(
                    node_id,
                    left_id,
                    label=" 0 ",
                    color="#22D3EE" if edge_hl else "#94A3B8",
                    fontcolor="#22D3EE" if edge_hl else "#CBD5E1",
                    penwidth="2.2" if edge_hl else "1.1",
                )
            if node.right is not None:
                right_id = _add_node(node.right, prefix + "1")
                edge_hl = highlight_code is not None and highlight_code.startswith(prefix + "1")
                dot.edge(
                    node_id,
                    right_id,
                    label=" 1 ",
                    color="#22D3EE" if edge_hl else "#94A3B8",
                    fontcolor="#22D3EE" if edge_hl else "#CBD5E1",
                    penwidth="2.2" if edge_hl else "1.1",
                )
        return node_id

    _add_node(root, "")
    return dot


def load_css() -> None:
    """Injecte la feuille de style CSS personnalisée."""
    css_path = Path(__file__).parent / "styles" / "theme.css"
    if css_path.exists():
        st.markdown(f"<style>{css_path.read_text(encoding='utf-8')}</style>", unsafe_allow_html=True)
