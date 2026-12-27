"""Page 5 — Décodage d'un fichier .huff et vérification d'intégrité CRC32."""

from __future__ import annotations

from pathlib import Path

import streamlit as st

from interface.components import render_kpi_card, render_page_header
from interface.utils import get_file_manager, record_operation
from src.file_manager import CorruptedHuffmanFileError


def render() -> None:
    render_page_header(
        "Décodage & Vérification",
        "Importez un fichier .huff v1 pour reconstruire l'arbre, décoder le flux et vérifier le CRC32.",
    )

    uploaded_huff = st.file_uploader("Importer un fichier compressé (.huff)", type=["huff"])

    if uploaded_huff is None:
        st.info("Sélectionnez un fichier `.huff` généré par HUFFMAN LAB (CLI ou interface) pour le décoder.")
        return

    fm = get_file_manager()
    temp_path = Path("data/output") / f"_tmp_{uploaded_huff.name}"
    temp_path.parent.mkdir(parents=True, exist_ok=True)
    temp_path.write_bytes(uploaded_huff.getvalue())

    try:
        decoded_text, file_data = fm.decompress_file(temp_path)
    except CorruptedHuffmanFileError as exc:
        record_operation(
            operation="Décompression",
            filename=uploaded_huff.name,
            original_bytes=0,
            compressed_bytes=len(uploaded_huff.getvalue()),
            status="Échec (corrompu)",
            details=str(exc),
        )
        st.error(f"Fichier .huff invalide ou corrompu : {exc}")
        return
    except Exception as exc:
        st.error(f"Erreur inattendue lors du décodage : {exc}")
        return
    finally:
        if temp_path.exists():
            temp_path.unlink(missing_ok=True)

    decoded_bytes = len(decoded_text.encode("utf-8"))
    if st.session_state.get("last_decoded_file_sig") != (uploaded_huff.name, file_data.crc32, file_data.real_bytes):
        st.session_state.last_decoded_file_sig = (uploaded_huff.name, file_data.crc32, file_data.real_bytes)
        record_operation(
            operation="Décompression",
            filename=uploaded_huff.name,
            original_bytes=decoded_bytes,
            compressed_bytes=file_data.real_bytes,
            status="Succès (CRC32 OK)",
            details=f"CRC32: {file_data.crc32:#010x}",
        )

    st.success(
        f"Intégrité vérifiée : CRC32 `{file_data.crc32:#010x}` valide, "
        f"{file_data.original_char_count} caractère(s) reconstruit(s)."
    )

    k1, k2, k3, k4 = st.columns(4)
    with k1:
        render_kpi_card("Taille .huff", f"{file_data.real_bytes} o")
    with k2:
        render_kpi_card("Taille reconstruite", f"{decoded_bytes} o")
    with k3:
        render_kpi_card("Bits utiles lus", str(file_data.bitstream_length))
    with k4:
        render_kpi_card("Contrôle CRC32", "VALIDE", f"{file_data.crc32:#010x}", accent_success=True)

    st.markdown("### Texte reconstruit")
    st.code(decoded_text if decoded_text else "(texte vide)", language="text")

    out_txt_name = f"{Path(uploaded_huff.name).stem}_decoded.txt"
    st.download_button(
        label="Télécharger le texte décodé (.txt)",
        data=decoded_text.encode("utf-8"),
        file_name=out_txt_name,
        mime="text/plain",
    )
