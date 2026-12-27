"""Page 4 — Encodage et exportation binaire .huff."""

from __future__ import annotations

from pathlib import Path

import pandas as pd
import streamlit as st

from interface.components import render_kpi_card, render_page_header
from interface.utils import (
    get_file_manager,
    get_manager,
    record_operation,
    run_compression_on_active_text,
)
from src.utils import format_char_display, format_gain, format_ratio


def render() -> None:
    render_page_header(
        "Encodage & Export .huff",
        "Génération du flux binaire optimisé O(n) et création du fichier binaire .huff v1.",
    )

    result = st.session_state.last_result
    if result is None or result.original_text != st.session_state.active_text:
        result = run_compression_on_active_text()

    text = result.original_text
    manager = get_manager()
    fm = get_file_manager()

    st.markdown("### Texte original")
    st.code(text if text else "(texte vide)", language="text")

    col_left, col_right = st.columns([1, 1.3])
    with col_left:
        st.markdown("### Table des codes")
        if result.codes:
            sorted_freq = manager.analyzer.sort_frequencies(result.frequencies)
            df = pd.DataFrame(
                [
                    {
                        "Caractère": format_char_display(ch),
                        "Fréquence": freq,
                        "Code": result.codes[ch],
                    }
                    for ch, freq in sorted_freq
                ]
            )
            st.dataframe(df, use_container_width=True, height=280)
        else:
            st.info("Aucun code (texte vide).")

    with col_right:
        st.markdown("### Flux binaire généré")
        k1, k2 = st.columns(2)
        with k1:
            render_kpi_card("Bits générés (théorique)", str(len(result.bitstream)))
        with k2:
            render_kpi_card(
                "Taux théorique",
                format_ratio(result.stats.theoretical_ratio),
                f"Gain : {format_gain(result.stats.theoretical_gain)}",
            )

        preview_bits = result.bitstream[:2000]
        if len(result.bitstream) > 2000:
            preview_bits += f"... (+{len(result.bitstream) - 2000} bits)"
        st.markdown(
            f'<div class="hl-bitstream">{preview_bits if preview_bits else "(flux vide)"}</div>',
            unsafe_allow_html=True,
        )

    st.markdown("### Générer et télécharger le fichier .huff v1")
    source_stem = Path(st.session_state.active_source_name).stem or "output"
    out_filename = st.text_input("Nom du fichier de sortie", value=f"{source_stem}.huff")

    if st.button("Compresser et préparer le fichier .huff", type="primary"):
        out_path = Path("data/output") / Path(out_filename).name
        try:
            real_bytes = fm.save_compressed(
                out_path,
                text,
                result.frequencies,
                result.bitstream,
            )
            updated_result = run_compression_on_active_text(real_bytes=real_bytes)
            st.session_state.last_huff_bytes = out_path.read_bytes()
            record_operation(
                operation="Compression",
                filename=out_path.name,
                original_bytes=updated_result.stats.original_bytes,
                compressed_bytes=real_bytes,
                status="Succès",
                details=f"Taux réel: {format_ratio(updated_result.stats.real_ratio)}",
            )
            st.success(
                f"Fichier `{out_path.name}` généré ({real_bytes} octets sur disque, "
                f"taux réel : {format_ratio(updated_result.stats.real_ratio)})."
            )
        except Exception as exc:
            st.error(f"Erreur lors de la génération du fichier .huff : {exc}")

    if st.session_state.last_huff_bytes is not None:
        st.download_button(
            label="Télécharger le fichier .huff",
            data=st.session_state.last_huff_bytes,
            file_name=Path(out_filename).name,
            mime="application/octet-stream",
        )
