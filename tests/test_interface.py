"""Tests fonctionnels de l'interface Streamlit HUFFMAN LAB via AppTest."""

from pathlib import Path

from streamlit.testing.v1 import AppTest


def test_app_renders_dashboard_and_navigates() -> None:
    app_path = str(Path(__file__).resolve().parent.parent / "interface" / "app.py")
    at = AppTest.from_file(app_path, default_timeout=15)
    at.run()
    assert not at.exception

    # Naviguer sur chaque page via le menu radio de la sidebar
    pages = [
        "Dashboard",
        "Analyse du texte",
        "Arbre de Huffman",
        "Encodage",
        "Décodage",
        "Comparaison",
        "Historique",
    ]
    for page in pages:
        at.sidebar.radio[0].set_value(page).run()
        assert not at.exception, f"Erreur sur la page {page}: {at.exception}"
