# Scénario vidéo de démonstration — HUFFMAN LAB (Maximum 2 minutes)

**Format :** Enregistrement d'écran de l'application réelle (`streamlit run interface/app.py`) avec prise de parole répartie entre les 3 membres du groupe (**MAJOCH Yassmine**, **KANBOUCH Ikram**, **BESSAR Bothayna**).

---

## Séquence 1 — Introduction et présentation (0:00 – 0:15 | 15 s)
- **Intervenante :** MAJOCH Yassmine
- **À l'écran :** Page 1 (**Dashboard**) de *HUFFMAN LAB*.
- **Actions :** Survol rapide des 4 cartes KPI et de l'encadré explicatif.
- **Texte oral :**
  > « Bonjour, nous sommes étudiantes en GLSID 2 à l'ENSET Mohammedia. Voici **HUFFMAN LAB**, notre implémentation du codage de Huffman en Python. Sans aucune bibliothèque de compression externe, notre moteur utilise une min-heap `heapq`, gère rigoureusement l'UTF-8 et produit un format binaire `.huff` vérifié par CRC32. »

---

## Séquence 2 — Analyse des fréquences (0:15 – 0:35 | 20 s)
- **Intervenante :** MAJOCH Yassmine
- **À l'écran :** Page 2 (**Analyse du texte**).
- **Actions :** Cliquer sur **Analyse du texte** dans la sidebar, puis charger `texte_long.txt` depuis la sidebar (ou coller l'exemple du cours) et montrer le tableau + le graphique Plotly.
- **Texte oral :**
  > « Sur la page *Analyse du texte*, nous pouvons saisir un texte ou importer un fichier `.txt` UTF-8. Le module `FrequencyAnalyzer` compte chaque caractère — y compris les espaces, accents et ponctuations — et affiche la distribution triée par fréquence décroissante. »

---

## Séquence 3 — Visualisation de l'arbre de Huffman (0:35 – 0:55 | 20 s)
- **Intervenante :** KANBOUCH Ikram
- **À l'écran :** Page 3 (**Arbre de Huffman**).
- **Actions :** Cliquer sur **Arbre de Huffman**, montrer le graphe Graphviz, puis sélectionner le caractère `'e'` dans la liste déroulante pour surligner son chemin.
- **Texte oral :**
  > « Dans l'onglet *Arbre de Huffman*, `HuffmanTree` fusionne les deux nœuds de poids minimal de façon déterministe grâce au tri Unicode préalable. Les branches gauches valent `0`, les droites `1`. En sélectionnant un caractère comme `e`, on visualise immédiatement son chemin et son code préfixe court. »

---

## Séquence 4 — Encodage et génération du fichier `.huff` (0:55 – 1:15 | 20 s)
- **Intervenante :** KANBOUCH Ikram
- **À l'écran :** Page 4 (**Encodage**).
- **Actions :** Cliquer sur **Encodage**, montrer la table des codes et le flux binaire, puis cliquer sur **Compresser et préparer le fichier .huff** et montrer le bouton de téléchargement.
- **Texte oral :**
  > « Sur la page *Encodage*, `HuffmanEncoder` transforme le texte en flux binaire en temps linéaire $O(n)$ grâce à la table de correspondance. En un clic, nous générons le fichier binaire `.huff v1` contenant l'en-tête, la table des fréquences et l'empreinte CRC32, prêt au téléchargement. »

---

## Séquence 5 — Décodage et vérification CRC32 (1:15 – 1:35 | 20 s)
- **Intervenante :** BESSAR Bothayna
- **À l'écran :** Page 5 (**Décodage**).
- **Actions :** Cliquer sur **Décodage**, importer le fichier `.huff` généré à l'étape précédente, montrer le bandeau vert **Intégrité vérifiée : CRC32 valide** et le texte reconstruit à l'identique.
- **Texte oral :**
  > « Passons au *Décodage* : en important le fichier `.huff`, `FileManager` valide la signature, les métadonnées et les bits de padding, reconstruit exactement le même arbre et décode le flux bit à bit. Le contrôle CRC32 confirme une restitution 100 % sans perte. »

---

## Séquence 6 — Comparaison des tailles et performances (1:35 – 1:50 | 15 s)
- **Intervenante :** BESSAR Bothayna
- **À l'écran :** Page 6 (**Comparaison**).
- **Actions :** Cliquer sur **Comparaison**, montrer le graphique comparatif (Original UTF-8 vs Théorique vs `.huff` réel), puis cliquer sur **Lancer le benchmark sur le texte actif**.
- **Texte oral :**
  > « La page *Comparaison* distingue le gain théorique du gain réel incluant les métadonnées — sur `texte_long.txt`, 45 % en théorique et 15,65 % en réel — et montre l'accélération majeure de l'encodage $O(n)$ face à la recherche naïve dans l'arbre. »

---

## Séquence 7 — Conclusion (1:50 – 2:00 | 10 s)
- **Intervenante :** BESSAR Bothayna
- **À l'écran :** Page 7 (**Historique**) ou retour rapide sur le **Dashboard**.
- **Actions :** Cliquer sur **Historique** pour montrer la trace des opérations effectuées.
- **Texte oral :**
  > « Toutes les opérations sont tracées dans l'*Historique*, et l'ensemble du projet est validé par 50 tests `pytest`. Merci pour votre attention ! »
