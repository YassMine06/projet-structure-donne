# Scénario vidéo de démonstration — HUFFMAN LAB

**Durée totale estimée :** 1 min 50 s (marge de sécurité de 10 s sous la limite de 2 minutes)  
**Format :** Enregistrement d'écran de l'application (`streamlit run interface/app.py`)  
**Répartition :** **MAJOCH Yassmine** (32 s) · **KANBOUCH Ikram** (38 s) · **BESSAR Bothayna** (40 s)

> **Préparation avant l'enregistrement :** ouvrir l'application sur le **Dashboard** et préparer les résultats du benchmark sur la page **Comparaison** afin de ne pas attendre d'exécution pendant la vidéo.

---

## Séquence 1 — Introduction et présentation (0:00 – 0:14 | 14 s)
- **Intervenante :** MAJOCH Yassmine
- **Action à l'écran :** Rester sur la page **Dashboard** et survoler brièvement les 4 cartes KPI. *(Prévoir 2–3 s de pause visuelle)*
- **Texte oral :**
  > « Bonjour, nous sommes étudiantes à l'ENSET Mohammedia en GLSID 2 et CCN 2. Voici **HUFFMAN LAB**, notre application Python de compression et décompression de texte basée sur l'algorithme de Huffman. »

---

## Séquence 2 — Analyse des fréquences (0:14 – 0:32 | 18 s)
- **Intervenante :** MAJOCH Yassmine
- **Action à l'écran :** Cliquer sur **Analyse du texte** dans la barre latérale, cliquer sur **Charger texte_long.txt**, puis montrer le tableau et le graphique des fréquences.
- **Texte oral :**
  > « Dans *Analyse du texte*, nous chargeons `texte_long.txt`. `FrequencyAnalyzer` compte chaque caractère — lettres, espaces, accents et ponctuation — et affiche leur distribution par fréquence décroissante. »

---

## Séquence 3 — Visualisation de l'arbre de Huffman (0:32 – 0:51 | 19 s)
- **Intervenante :** KANBOUCH Ikram
- **Action à l'écran :** Cliquer sur **Arbre de Huffman**, laisser le graphe s'afficher, puis sélectionner le caractère `e` dans la liste déroulante pour surligner son chemin.
- **Texte oral :**
  > « Sur *Arbre de Huffman*, `HuffmanTree` construit l'arbre binaire en plaçant `0` à gauche et `1` à droite. En sélectionnant `e`, nous visualisons son chemin et son code binaire. »

---

## Séquence 4 — Encodage et génération du fichier `.huff` (0:51 – 1:10 | 19 s)
- **Intervenante :** KANBOUCH Ikram
- **Action à l'écran :** Cliquer sur **Encodage**, montrer la table des codes et le flux binaire, puis cliquer sur **Compresser et préparer le fichier .huff**.
- **Texte oral :**
  > « Dans *Encodage*, une fois la table des codes construite, `HuffmanEncoder` génère le flux binaire en temps linéaire $O(n)$. En un clic, nous créons le fichier `.huff` prêt au téléchargement. »

---

## Séquence 5 — Décodage et vérification CRC32 (1:10 – 1:29 | 19 s)
- **Intervenante :** BESSAR Bothayna
- **Action à l'écran :** Cliquer sur **Décodage**, importer le fichier `.huff` généré, puis montrer le bandeau vert **Intégrité vérifiée** et le texte reconstruit.
- **Texte oral :**
  > « Passons au *Décodage* : en important le fichier `.huff`, l'application reconstruit l'arbre et décode le texte. Le contrôle CRC32 vérifie l'intégrité des données et confirme une restitution identique à l'original. »

---

## Séquence 6 — Comparaison des gains (1:29 – 1:42 | 13 s)
- **Intervenante :** BESSAR Bothayna
- **Action à l'écran :** Cliquer sur **Comparaison**, puis montrer les cartes KPI et le graphique comparatif (avec les résultats du benchmark déjà affichés).
- **Texte oral :**
  > « Dans *Comparaison*, on observe sur `texte_long.txt` un gain théorique de 45,08 % et un gain réel de 15,65 % avec les métadonnées. »

---

## Séquence 7 — Historique et conclusion (1:42 – 1:50 | 8 s)
- **Intervenante :** BESSAR Bothayna
- **Action à l'écran :** Cliquer sur **Historique** pour afficher le journal des opérations effectuées.
- **Texte oral :**
  > « Enfin, toutes les opérations sont enregistrées dans l'*Historique*, et l'ensemble est validé par 50 tests `pytest`. Merci ! »

---

## Récapitulatif de vérification

| Intervenante | Séquences | Durée |
|---|---|---|
| **MAJOCH Yassmine** | 1 et 2 (Introduction, Analyse) | **32 s** |
| **KANBOUCH Ikram** | 3 et 4 (Arbre, Encodage) | **38 s** |
| **BESSAR Bothayna** | 5, 6 et 7 (Décodage, Comparaison, Conclusion) | **40 s** |
| **Total** | **7 séquences** | **1 min 50 s (110 s)** |
