"""Point d'entrée principal de l'application Streamlit HUFFMAN LAB."""

from __future__ import annotations

import sys
from pathlib import Path

# Garantit que la racine du projet est dans sys.path lors d'un lancement `streamlit run interface/app.py`
ROOT_DIR = Path(__file__).resolve().parent.parent
if str(ROOT_DIR) not in sys.path:
    sys.path.insert(0, str(ROOT_DIR))

import streamlit as st

from interface.pages import (
    analysis,
    comparison,
    decoding,
    encoding,
    history,
    tree_view,
)
from interface.pages import dashboard
from interface.utils import (
    DEFAULT_SAMPLE_TEXT,
    get_file_manager,
    init_session_state,
    load_css,
    run_compression_on_active_text,
)

PAGES = {
    "Dashboard": dashboard.render,
    "Analyse du texte": analysis.render,
    "Arbre de Huffman": tree_view.render,
    "Encodage": encoding.render,
    "Décodage": decoding.render,
    "Comparaison": comparison.render,
    "Historique": history.render,
}


def main() -> None:
    st.set_page_config(
        page_title="HUFFMAN LAB — Intelligent Text Compression",
        page_icon="🔬",
        layout="wide",
        initial_sidebar_state="expanded",
    )

    load_css()
    init_session_state()

    with st.sidebar:
        st.markdown(
            """
            <div class="hl-brand">
                <div class="hl-brand-title">HUFFMAN LAB</div>
                <div class="hl-brand-sub">Intelligent Text Compression</div>
            </div>
            """,
            unsafe_allow_html=True,
        )

        selected_page = st.radio(
            "Navigation",
            list(PAGES.keys()),
            index=list(PAGES.keys()).index(st.session_state.current_page),
            label_visibility="collapsed",
        )
        if selected_page != st.session_state.current_page:
            st.session_state.current_page = selected_page
            st.rerun()

        st.markdown("---")
        st.caption("Jeux d'essai rapides")
        if st.button("Charger exemple du cours", use_container_width=True):
            st.session_state.active_text = DEFAULT_SAMPLE_TEXT
            st.session_state.active_source_name = "exemple_cours.txt"
            run_compression_on_active_text()
            st.rerun()

        long_sample = ROOT_DIR / "data" / "input" / "texte_long.txt"
        if long_sample.exists() and st.button("Charger texte_long.txt", use_container_width=True):
            st.session_state.active_text = get_file_manager().read_text(long_sample)
            st.session_state.active_source_name = "texte_long.txt"
            run_compression_on_active_text()
            st.rerun()

        st.markdown("---")
        st.caption(
            "ENSET Mohammedia — GLSID 2 / CCN 2\n\n"
            "Structures de données (2026-2027)\n\n"
            "• MAJOCH Yassmine (GLSID 2)\n"
            "• KANBOUCH Ikram (GLSID 2)\n"
            "• BESSAR Bothayna (CCN 2)"
        )

    PAGES[st.session_state.current_page]()


if __name__ == "__main__":
    main()
