"""Page 7 — Historique des opérations de compression et décompression."""

from __future__ import annotations

import pandas as pd
import streamlit as st

from interface.components import render_kpi_card, render_page_header
from interface.utils import get_file_manager


def render() -> None:
    render_page_header(
        "Historique des opérations",
        "Journal des compressions et décompressions exécutées avec HUFFMAN LAB.",
    )

    history = st.session_state.get("session_history", [])

    c1, c2, c3 = st.columns(3)
    with c1:
        render_kpi_card("Opérations enregistrées", str(len(history)))
    with c2:
        comp_cnt = sum(1 for h in history if h.get("operation") == "Compression")
        render_kpi_card("Compressions", str(comp_cnt))
    with c3:
        dec_cnt = sum(1 for h in history if h.get("operation") == "Décompression")
        render_kpi_card("Décompressions", str(dec_cnt))

    if not history:
        st.info("Aucune opération enregistrée pour le moment. Compressez ou décompressez un fichier pour alimenter l'historique.")
        return

    df = pd.DataFrame(
        [
            {
                "Date": item.get("date", ""),
                "Opération": item.get("operation", ""),
                "Fichier": item.get("filename", ""),
                "Taille originale (o)": item.get("original_bytes", 0),
                "Taille compressée (o)": item.get("compressed_bytes", "—"),
                "Résultat": item.get("status", ""),
                "Détails": item.get("details", ""),
            }
            for item in history
        ]
    )
    st.dataframe(df, use_container_width=True, height=400)

    if st.button("Effacer l'historique"):
        st.session_state.session_history = []
        hp = get_file_manager().history_path
        if hp.exists():
            hp.unlink(missing_ok=True)
        st.rerun()
