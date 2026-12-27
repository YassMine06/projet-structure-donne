"""Page 2 — Analyse du texte et distribution des fréquences."""

from __future__ import annotations

import pandas as pd
import streamlit as st

from interface.components import (
    render_frequency_chart,
    render_kpi_card,
    render_page_header,
)
from interface.utils import get_manager, run_compression_on_active_text
from src.utils import format_char_display


def render() -> None:
    render_page_header(
        "Analyse du texte",
        "Saisissez un texte ou importez un fichier .txt UTF-8 pour analyser ses caractères et fréquences.",
    )

    col_in, col_up = st.columns([2, 1])
    with col_up:
        uploaded = st.file_uploader("Importer un fichier (.txt)", type=["txt"])
        if uploaded is not None:
            try:
                content = uploaded.getvalue().decode("utf-8")
                if (
                    st.session_state.active_text != content
                    or st.session_state.active_source_name != uploaded.name
                ):
                    st.session_state.active_text = content
                    st.session_state.active_source_name = uploaded.name
                    run_compression_on_active_text()
                    st.success(f"Fichier '{uploaded.name}' chargé ({len(content)} caractères).")
            except UnicodeDecodeError:
                st.error("Le fichier importé n'est pas encodé en UTF-8 valide.")

    with col_in:
        new_text = st.text_area(
            "Zone de saisie (UTF-8)",
            value=st.session_state.active_text,
            height=150,
            key="analysis_text_area",
        )
        if st.button("Analyser ce texte", type="primary"):
            st.session_state.active_text = new_text
            if uploaded is None:
                st.session_state.active_source_name = "saisie_manuelle.txt"
            run_compression_on_active_text()

    text = st.session_state.active_text
    manager = get_manager()
    frequencies = manager.analyzer.analyze(text)
    sorted_freq = manager.analyzer.sort_frequencies(frequencies)
    utf8_bytes = len(text.encode("utf-8"))

    k1, k2, k3, k4 = st.columns(4)
    with k1:
        render_kpi_card("Caractères totaux", str(len(text)))
    with k2:
        render_kpi_card("Caractères distincts", str(len(frequencies)))
    with k3:
        render_kpi_card("Taille UTF-8", f"{utf8_bytes} octets", f"{utf8_bytes * 8} bits")
    with k4:
        top_char = format_char_display(sorted_freq[0][0]) if sorted_freq else "—"
        top_cnt = f"{sorted_freq[0][1]} occ." if sorted_freq else "Texte vide"
        render_kpi_card("Symbole le plus fréquent", top_char, top_cnt)

    if not sorted_freq:
        st.warning("Le texte actif est vide. Saisissez ou importez un texte pour afficher la distribution.")
        return

    st.markdown("### Tableau et graphique des fréquences")
    c_tbl, c_chart = st.columns([1, 1.4])
    with c_tbl:
        total = len(text)
        df = pd.DataFrame(
            [
                {
                    "Caractère": format_char_display(ch),
                    "Unicode": f"U+{ord(ch):04X}",
                    "Fréquence": freq,
                    "Part (%)": round((freq / total) * 100, 2),
                }
                for ch, freq in sorted_freq
            ]
        )
        st.dataframe(df, use_container_width=True, height=380)

    with c_chart:
        render_frequency_chart(sorted_freq)
