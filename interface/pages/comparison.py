"""Page 6 — Comparaison des tailles, taux/gains et benchmark des encodeurs."""

from __future__ import annotations

from pathlib import Path

import pandas as pd
import plotly.graph_objects as go
import streamlit as st

from interface.components import (
    render_kpi_card,
    render_page_header,
    render_size_comparison_chart,
)
from interface.utils import (
    get_file_manager,
    get_manager,
    run_compression_on_active_text,
)
from src.utils import format_gain, format_ratio


def render() -> None:
    render_page_header(
        "Comparaison & Benchmarks",
        "Analyse comparative entre taille UTF-8, flux théorique Huffman, fichier réel .huff et temps d'encodage.",
    )

    result = st.session_state.last_result
    if result is None or result.original_text != st.session_state.active_text:
        result = run_compression_on_active_text()

    manager = get_manager()
    fm = get_file_manager()
    text = result.original_text

    # Mesurer la taille réelle d'un fichier .huff temporaire si non encore mesurée
    real_bytes = result.stats.real_bytes
    if real_bytes is None:
        tmp_huff = Path("data/output/_compare_tmp.huff")
        try:
            real_bytes = fm.save_compressed(tmp_huff, text, result.frequencies, result.bitstream)
        finally:
            if tmp_huff.exists():
                tmp_huff.unlink(missing_ok=True)
        result = run_compression_on_active_text(real_bytes=real_bytes)

    stats = result.stats
    real_bits = stats.real_bytes * 8 if stats.real_bytes is not None else None

    c1, c2, c3, c4 = st.columns(4)
    with c1:
        render_kpi_card(
            "Original (UTF-8)",
            f"{stats.original_bytes} o",
            f"{stats.original_bits} bits",
        )
    with c2:
        render_kpi_card(
            "Théorique (flux)",
            f"{stats.theoretical_bits} bits",
            f"Taux : {format_ratio(stats.theoretical_ratio)} | Gain : {format_gain(stats.theoretical_gain)}",
        )
    with c3:
        render_kpi_card(
            "Réel (.huff v1)",
            f"{stats.real_bytes} o",
            f"Taux : {format_ratio(stats.real_ratio)} | Gain : {format_gain(stats.real_gain)}",
        )
    with c4:
        header_overhead = (stats.real_bytes * 8 - stats.theoretical_bits) if stats.real_bytes is not None else 0
        render_kpi_card(
            "Surcoût métadonnées",
            f"{max(0, header_overhead // 8)} o",
            "En-tête + table + padding",
        )

    render_size_comparison_chart(
        original_bits=stats.original_bits,
        theoretical_bits=stats.theoretical_bits,
        real_bits=real_bits,
    )

    st.markdown("### Benchmark réel : Encodage optimisé O(n) vs Encodage naïf O(n·h)")
    if st.button("Lancer le benchmark sur le texte actif", type="primary"):
        timings = manager.benchmark_encoders(text)
        st.session_state.last_benchmark = timings

    timings = st.session_state.get("last_benchmark")
    if timings is not None:
        opt_ms = timings["optimized_seconds"] * 1000
        naive_ms = timings["naive_seconds"] * 1000
        speedup = (naive_ms / opt_ms) if opt_ms > 0 else 0.0

        b1, b2, b3 = st.columns(3)
        with b1:
            render_kpi_card("Encodage optimisé O(n)", f"{opt_ms:.4f} ms", accent_success=True)
        with b2:
            render_kpi_card("Encodage naïf O(n·h)", f"{naive_ms:.4f} ms")
        with b3:
            render_kpi_card("Accélération", f"×{speedup:.1f}" if speedup > 0 else "N/A")

        fig_bench = go.Figure(
            data=[
                go.Bar(
                    x=["Optimisé O(n)", "Naïf O(n·h)"],
                    y=[opt_ms, naive_ms],
                    marker_color=["#16A34A", "#2563EB"],
                    text=[f"{opt_ms:.4f} ms", f"{naive_ms:.4f} ms"],
                    textposition="auto",
                )
            ]
        )
        fig_bench.update_layout(
            title="Temps d'exécution mesuré (ms)",
            paper_bgcolor="rgba(0,0,0,0)",
            plot_bgcolor="rgba(15,23,42,0.6)",
            font=dict(color="#F8FAFC"),
            yaxis_title="Millisecondes",
            margin=dict(l=20, r=20, t=45, b=20),
        )
        st.plotly_chart(fig_bench, use_container_width=True)

        df_bench = pd.DataFrame(
            [
                {"Approche": "Encodage optimisé (table de hachage)", "Complexité": "O(n)", "Temps (ms)": round(opt_ms, 4)},
                {"Approche": "Encodage naïf (parcours d'arbre)", "Complexité": "O(n · h)", "Temps (ms)": round(naive_ms, 4)},
            ]
        )
        st.dataframe(df_bench, use_container_width=True)
    else:
        st.info("Cliquez sur le bouton ci-dessus pour exécuter une mesure réelle sur le texte actif.")
