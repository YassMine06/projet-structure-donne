"""Page 3 — Visualisation Graphviz de l'arbre de Huffman."""

from __future__ import annotations

import pandas as pd
import streamlit as st

from interface.components import render_kpi_card, render_page_header
from interface.utils import (
    build_huffman_digraph,
    get_manager,
    run_compression_on_active_text,
)
from src.utils import format_char_display


def render() -> None:
    render_page_header(
        "Arbre de Huffman",
        "Visualisation Graphviz de l'arbre binaire déterministe (0 à gauche, 1 à droite).",
    )

    result = st.session_state.last_result
    if result is None or result.original_text != st.session_state.active_text:
        result = run_compression_on_active_text()

    if result.root is None:
        st.warning("L'arbre est vide car le texte actif est vide.")
        return

    manager = get_manager()
    depth = manager.tree.get_depth()
    node_count = manager.tree.count_nodes()

    c1, c2, c3 = st.columns(3)
    with c1:
        render_kpi_card("Feuilles (symboles)", str(len(result.codes)))
    with c2:
        render_kpi_card("Nœuds totaux", str(node_count), "Internes + feuilles")
    with c3:
        render_kpi_card("Profondeur maximale", str(depth), "Longueur max d'un code")

    sorted_freq = manager.analyzer.sort_frequencies(result.frequencies)
    char_options = ["(Aucun surlignage)"] + [
        f"{format_char_display(ch)}  [code: {result.codes[ch]}]"
        for ch, _ in sorted_freq
    ]
    selected = st.selectbox("Mettre en évidence le chemin d'un caractère", char_options)

    highlight_code: str | None = None
    if selected != "(Aucun surlignage)":
        idx = char_options.index(selected) - 1
        target_char = sorted_freq[idx][0]
        highlight_code = result.codes[target_char]
        st.info(
            f"Chemin vers **{format_char_display(target_char)}** : "
            f"`{highlight_code}` ({len(highlight_code)} bit(s), fréquence {result.frequencies[target_char]})."
        )

    digraph = build_huffman_digraph(result.root, highlight_code=highlight_code)
    if digraph is not None:
        st.graphviz_chart(digraph, use_container_width=True)
        with st.expander("Voir le source Graphviz (.dot)"):
            st.code(digraph.source, language="dot")

    st.markdown("### Table des codes binaires générés")
    df_codes = pd.DataFrame(
        [
            {
                "Caractère": format_char_display(ch),
                "Fréquence": freq,
                "Code binaire": result.codes[ch],
                "Longueur (bits)": len(result.codes[ch]),
            }
            for ch, freq in sorted_freq
        ]
    )
    st.dataframe(df_codes, use_container_width=True, height=300)
