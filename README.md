# HUFFMAN LAB — Intelligent Text Compression

Système complet de compression et décompression de texte sans perte basé sur le **codage de Huffman**, réalisé dans le cadre du module **Structures de données** à l'**ENSET Mohammedia** (Filières **GLSID 2 / CCN 2**, année universitaire **2026-2027**, encadré par **Pr. RETAL Sara**).

---

## Table des matières

1. [Présentation et problématique](#1-présentation-et-problématique)
2. [Fonctionnalités](#2-fonctionnalités)
3. [Aperçu de l'interface](#3-aperçu-de-linterface)
4. [Architecture du projet](#4-architecture-du-projet)
5. [Technologies utilisées](#5-technologies-utilisées)
6. [Installation](#6-installation)
7. [Utilisation](#7-utilisation)
8. [Format binaire `.huff v1`](#8-format-binaire-huff-v1)
9. [Tests et complexités](#9-tests-et-complexités)
10. [Auteurs et références](#10-auteurs-et-références)

---

## 1. Présentation et problématique

Dans un encodage à longueur fixe (8 bits par caractère en ASCII, ou 1 à 4 octets en UTF-8), chaque caractère occupe un espace constant quelle que soit sa fréquence d'apparition. **HUFFMAN LAB** implémente manuellement l'algorithme de Huffman en Python à l'aide d'une file de priorité *min-heap* (`heapq`), afin d'attribuer des codes binaires préfixes courts aux symboles fréquents tout en garantissant une restitution exacte bit à bit (`decoded_text == original_text`) et une mesure rigoureuse du gain réel (métadonnées incluses).

---

## 2. Fonctionnalités

- **Analyse Unicode / UTF-8** : gestion complète des espaces, tabulations, retours à la ligne, ponctuation, accents et emojis.
- **Arbre de Huffman déterministe** : tri préalable des symboles par ordre Unicode croissant (`ord(char)`) puis insertion `(frequency, order_id, node)` dans `heapq`.
- **Encodage optimisé $O(n)$ et naïf $O(n \cdot h)$** : table de correspondance pré-calculée + mode comparatif.
- **Format binaire `.huff v1` auto-suffisant** : signature `HUFF`, version, flags, longueur exacte du flux binaire, padding nul, table des fréquences UTF-8 et empreinte `CRC32`.
- **Interface CLI (`main.py`)** : commandes `analyze`, `compress`, `decompress`, `benchmark`.
- **Application web Streamlit (`interface/app.py`)** : 7 pages interactives avec visualisation **Graphviz** et graphiques **Plotly**.

---

## 3. Aperçu de l'interface

| Dashboard | Arbre de Huffman (Graphviz) |
|---|---|
| ![Dashboard](docs/screenshots/page_1_dashboard.png) | ![Arbre](docs/screenshots/page_3_arbre.png) |

| Encodage & Export `.huff` | Comparaison & Benchmarks |
|---|---|
| ![Encodage](docs/screenshots/page_4_encodage.png) | ![Comparaison](docs/screenshots/page_6_comparaison.png) |

---

## 4. Architecture du projet

```text
huffman-project/
├── .streamlit/config.toml        # Configuration thème sombre HUFFMAN LAB
├── data/
│   ├── input/                    # Jeux d'essai (.txt)
│   └── output/                   # Fichiers .huff, sorties décodées et history.json
├── diagrams/                     # Diagrammes UML (SVG et PNG haute résolution)
├── docs/
│   ├── screenshots/              # Captures réelles des 7 pages Streamlit
│   ├── rapport.pdf               # Rapport académique (ReportLab)
│   └── scenario_video.md         # Scénario de démonstration <= 2 minutes
├── interface/
│   ├── app.py                    # Point d'entrée Streamlit
│   ├── components.py             # Cartes KPI et graphiques Plotly
│   ├── utils.py                  # Session state et générateur Graphviz DOT
│   ├── styles/theme.css          # Charte graphique
│   └── pages/                    # 7 pages modulaires
├── src/
│   ├── node.py                   # Classe Node
│   ├── frequency.py              # FrequencyAnalyzer
│   ├── huffman_tree.py           # HuffmanTree (min-heap heapq)
│   ├── encoder.py                # HuffmanEncoder (optimisé O(n) + naïf)
│   ├── decoder.py                # HuffmanDecoder
│   ├── compression.py            # CompressionManager, CompressionResult, CompressionStats
│   ├── file_manager.py           # FileManager (.huff v1, CRC32, historique)
│   └── utils.py                  # Validations uint32/uint64 et formatage
├── tests/                        # Suite pytest (50 tests)
├── main.py                       # Interface en ligne de commande (CLI)
├── requirements.txt
└── .gitignore
```

---

## 5. Technologies utilisées

- **Python 3.10+** (testé sous Python 3.12.7) — `heapq`, `struct`, `zlib`, `argparse`
- **Streamlit** — Interface web interactive multi-pages
- **Graphviz** (`graphviz` Python) — Rendu de l'arbre de Huffman
- **Plotly & Pandas** — Graphiques statistiques et tableaux interactifs
- **Pytest** — Tests unitaires, d'intégration CLI et UI (`AppTest`)
- **ReportLab** — Génération du rapport académique PDF

---

## 6. Installation

### Prérequis
- Python 3.10 ou supérieur

### Étapes
```bash
# 1. Créer et activer un environnement virtuel
python -m venv .venv
# Windows PowerShell :
.venv\Scripts\Activate.ps1
# Linux / macOS :
# source .venv/bin/activate

# 2. Installer les dépendances
pip install -r requirements.txt
```

---

## 7. Utilisation

### Lancer l'interface graphique Streamlit
```bash
streamlit run interface/app.py
```

### Utiliser la ligne de commande (CLI)
```bash
# Analyser un fichier texte
python main.py analyze data/input/exemple_cours.txt

# Compresser un fichier texte en .huff
python main.py compress data/input/texte_long.txt -o data/output/texte_long.huff

# Décompresser un fichier .huff avec vérification CRC32
python main.py decompress data/output/texte_long.huff -o data/output/texte_long_decoded.txt

# Comparer l'encodage optimisé O(n) et naïf O(n*h)
python main.py benchmark data/input/texte_long.txt
```

---

## 8. Format binaire `.huff v1`

Encodage **big-endian (`>`)** composé d'un en-tête fixe de **27 octets** (`>4sBBIQBII`), de la table des fréquences UTF-8, puis du payload binaire empaqueté MSB-first :

| Champ | Taille | Type | Description |
|---|---|---|---|
| `Magic` | 4 o | `bytes` | Signature fixe `b"HUFF"` |
| `Version` / `Flags` | 1 + 1 o | `uint8` | `Version = 1`, `Flags = 0` |
| `OriginalCharCount` | 4 o | `uint32` | Nombre de caractères du texte original |
| `BitstreamLength` | 8 o | `uint64` | Longueur exacte du flux binaire utile (bits) |
| `PaddingBits` | 1 o | `uint8` | Bits de bourrage (`0..7`), vérifiés nuls |
| `CRC32` | 4 o | `uint32` | Empreinte `zlib.crc32` du texte original UTF-8 |
| `SymbolCount` | 4 o | `uint32` | Nombre $k$ de symboles distincts |
| Table des fréquences | Variable | $k$ entrées | `CharByteLen` (`uint8`) + `CharBytes` (UTF-8) + `Frequency` (`uint32`) |
| Payload compressé | $\lceil L/8 \rceil$ o | `bytes` | Flux binaire empaqueté MSB-first |

---

## 9. Tests et complexités

### Exécuter les tests
```bash
python -m pytest tests/ -v
```
Résultat vérifié : **50 tests réussis** (tests unitaires, cas limites, corruptions `.huff`, CLI et navigation Streamlit).

### Complexités algorithmiques
- **Analyse des fréquences** : $O(n)$
- **Construction de l'arbre (`heapq`)** : $O(k \log k)$
- **Génération des codes (DFS)** : $O(k)$
- **Encodage optimisé** : $O(n)$ (contre $O(n \cdot h)$ en recherche naïve)
- **Décodage bit à bit** : $O(L)$ où $L$ est le nombre de bits du flux

---

## 10. Auteurs et références

**Membres du groupe (ENSET Mohammedia, 2026-2027) :**
- **MAJOCH Yassmine** — GLSID 2
- **KANBOUCH Ikram** — GLSID 2
- **BESSAR Bothayna** — CCN 2

**Encadrante :** Pr. RETAL Sara

**Références :**
- D. A. Huffman, *A Method for the Construction of Minimum-Redundancy Codes*, Proceedings of the IRE, 1952.
- Documentation officielle Python 3 (`heapq`, `struct`, `zlib`), Streamlit, Graphviz, Plotly, Pytest et ReportLab.
- Assistant IA (Google Antigravity) utilisé en appui à la structuration, aux tests et à la documentation, conformément aux consignes du module.
