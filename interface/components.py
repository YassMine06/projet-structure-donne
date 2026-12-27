"""Composants visuels réutilisables pour HUFFMAN LAB."""

from __future__ import annotations

import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st

from src.utils import format_char_display


def render_page_header(title: str, subtitle: str) -> None:
    """Affiche l'en-tête stylisé d'une page."""
    st.markdown(
        f"""
        <div class="hl-header">
            <h1>{title}</h1>
            <p>{subtitle}</p>
        </div>
        """,
        unsafe_allow_html=True,
    )


def render_kpi_card(
    label: str,
    value: str,
    subtext: str = "",
    accent_success: bool = False,
) -> None:
    """Affiche une carte statistique KPI."""
    val_cls = "hl-card-value hl-card-success" if accent_success else "hl-card-value"
    sub_html = f'<div class="hl-card-sub">{subtext}</div>' if subtext else ""
    st.markdown(
        f"""
        <div class="hl-card">
            <div class="hl-card-label">{label}</div>
            <div class="{val_cls}">{value}</div>
            {sub_html}
        </div>
        """,
        unsafe_allow_html=True,
    )


def render_frequency_chart(sorted_frequencies: list[tuple[str, int]]) -> None:
    """Affiche un graphique Plotly en barres des fréquences de caractères."""
    if not sorted_frequencies:
        st.info("Aucun caractère à afficher.")
        return

    df = pd.DataFrame(
        [
            {"Symbole": format_char_display(ch), "Fréquence": freq}
            for ch, freq in sorted_frequencies[:25]
        ]
    )
    fig = px.bar(
        df,
        x="Symbole",
        y="Fréquence",
        color="Fréquence",
        color_continuous_scale=["#2563EB", "#22D3EE"],
        title="Distribution des fréquences (Top 25 symboles)",
    )
    fig.update_layout(
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(15,23,42,0.6)",
        font=dict(color="#F8FAFC"),
        coloraxis_showscale=False,
        margin=dict(l=20, r=20, t=45, b=20),
    )
    st.plotly_chart(fig, use_container_width=True)


def render_size_comparison_chart(
    original_bits: int,
    theoretical_bits: int,
    real_bits: int | None,
) -> None:
    """Affiche un graphique comparatif des tailles en bits."""
    labels = ["Original (UTF-8)", "Flux Huffman (théorique)"]
    values = [original_bits, theoretical_bits]
    colors = ["#64748B", "#22D3EE"]

    if real_bits is not None:
        labels.append("Fichier .huff (réel)")
        values.append(real_bits)
        colors.append("#2563EB")

    fig = go.Figure(
        data=[
            go.Bar(
                x=labels,
                y=values,
                marker_color=colors,
                text=[f"{v} bits" for v in values],
                textposition="auto",
            )
        ]
    )
    fig.update_layout(
        title="Comparaison des tailles (en bits)",
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(15,23,42,0.6)",
        font=dict(color="#F8FAFC"),
        yaxis_title="Bits",
        margin=dict(l=20, r=20, t=45, b=20),
    )
    st.plotly_chart(fig, use_container_width=True)
