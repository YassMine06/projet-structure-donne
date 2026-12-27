"""Tests d'intégration de la ligne de commande (main.py)."""

from pathlib import Path

from main import main


def test_cli_compress_decompress_roundtrip(tmp_path: Path, capsys) -> None:
    src_txt = tmp_path / "input.txt"
    huff_file = tmp_path / "out.huff"
    restored_txt = tmp_path / "restored.txt"

    original = "je veux et j’exige d’exquises excuses\nAvec accents éàç 🚀"
    src_txt.write_text(original, encoding="utf-8")

    code_c = main(["compress", str(src_txt), "-o", str(huff_file)])
    assert code_c == 0
    assert huff_file.exists()

    code_d = main(["decompress", str(huff_file), "-o", str(restored_txt)])
    assert code_d == 0
    assert restored_txt.read_text(encoding="utf-8") == original

    out = capsys.readouterr().out
    assert "Compression réussie" in out
    assert "Décompression réussie" in out


def test_cli_analyze_and_benchmark(tmp_path: Path, capsys) -> None:
    src_txt = tmp_path / "sample.txt"
    src_txt.write_text("Algorithme de Huffman " * 10, encoding="utf-8")

    assert main(["analyze", str(src_txt)]) == 0
    assert main(["benchmark", str(src_txt)]) == 0
    out = capsys.readouterr().out
    assert "Table des fréquences" in out
    assert "Benchmark Encodeurs" in out


def test_cli_decompress_corrupted_returns_error(tmp_path: Path, capsys) -> None:
    bad_file = tmp_path / "bad.huff"
    bad_file.write_bytes(b"INVALID_CONTENT")

    rc = main(["decompress", str(bad_file)])
    assert rc == 1
    err = capsys.readouterr().err
    assert "Erreur d'intégrité" in err
