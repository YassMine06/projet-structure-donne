"""Page 1 — Dashboard de HUFFMAN LAB."""

from __future__ import annotations

import streamlit as st

from interface.components import render_kpi_card, render_page_header
from interface.utils import run_compression_on_active_text
from src.utils import format_gain, format_ratio


def render() -> None:
    render_page_header(
        "HUFFMAN LAB — Intelligent Text Compression",
        "Laboratoire interactif de compression sans perte par codage de Huffman (ENSET Mohammedia — GLSID 2 / CCN 2).",
    )

    st.markdown(
        """
        <div class="hl-info-box">
            <strong>Principe du codage de Huffman :</strong> au lieu d'attribuer une taille fixe (8 à 32 bits en UTF-8)
            à chaque caractère, l'algorithme construit un arbre binaire strict à l'aide d'une file de priorité
            (<em>min-heap</em> via <code>heapq</code>) afin d'assigner des codes préfixes courts aux symboles les plus fréquents.
        </div>
        """,
        unsafe_allow_html=True,
    )
    st.markdown("<br>", unsafe_allow_html=True)

    result = st.session_state.last_result
    if result is None:
        result = run_compression_on_active_text()

    stats = result.stats
    col1, col2, col3, col4 = st.columns(4)
    with col1:
        render_kpi_card(
            "Texte actif",
            f"{stats.original_chars} car.",
            f"Source : {st.session_state.active_source_name}",
        )
    with col2:
        render_kpi_card(
            "Taille originale (UTF-8)",
            f"{stats.original_bytes} o",
            f"{stats.original_bits} bits",
        )
    with col3:
        render_kpi_card(
            "Flux compressé (théorique)",
            f"{stats.theoretical_bits} bits",
            f"Taux : {format_ratio(stats.theoretical_ratio)}",
        )
    with col4:
        render_kpi_card(
            "Gain théorique",
            format_gain(stats.theoretical_gain),
            f"{stats.saved_bits} bits économisés",
            accent_success=True,
        )

    st.markdown("### Accès rapide aux modules")
    q1, q2, q3, q4 = st.columns(4)
    with q1:
        if st.button("Analyser un texte", use_container_width=True):
            st.session_state.current_page = "Analyse du texte"
            st.rerun()
    with q2:
        if st.button("Visualiser l'arbre", use_container_width=True):
            st.session_state.current_page = "Arbre de Huffman"
            st.rerun()
    with q3:
        if st.button("Encoder & .huff", use_container_width=True):
            st.session_state.current_page = "Encodage"
            st.rerun()
    with q4:
        if st.button("Décoder un .huff", use_container_width=True):
            st.session_state.current_page = "Décodage"
            st.rerun()

    st.markdown("### Aperçu du texte actif")
    preview = result.original_text[:400] + ("..." if len(result.original_text) > 400 else "")
    st.code(preview if preview else "(texte vide)", language="text")
