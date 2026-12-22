# Recette — Session 05 — Guide utilisateur du carnet

Préparation, depuis un clone propre de la branche de la session, sous Python 3.12 :

```bash
python3.12 -m venv /tmp/venv-carnet && . /tmp/venv-carnet/bin/activate
python -m pip install -e ".[dev]"
export RECETTE="$(mktemp -d)"
export CARNET_FICHIER="$RECETTE/notes.json"
```

| N° | Vérification | Commande | Résultat attendu | Critère |
| --- | --- | --- | --- | --- |
| 1 | Une section par commande | `for c in ajouter lister chercher exporter; do grep -c "^#.*$c" docs/GUIDE.md; done` | Au moins `1` pour chaque commande | 1 |
| 2 | Un exemple par commande | `for c in ajouter lister chercher exporter --version; do grep -c -- "^carnet $c" docs/GUIDE.md; done` | Au moins `1` pour chacune | 1 |
| 3 | Le test détecte une commande non documentée | Copie de travail jetable : ajouter `sub.add_parser("essai")` dans `build_parser()`, lancer `python -m pytest tests/test_guide.py`, puis `git checkout -- src/` | Le test échoue en nommant `essai`, puis repasse après restauration | 2 |
| 4 | Installation, stockage, codes de sortie | `grep -n "pip install" docs/GUIDE.md; grep -n "CARNET_FICHIER" docs/GUIDE.md; grep -n -i "code de sortie" docs/GUIDE.md` | Les trois sujets sont présents | 3 |
| 5 | Exemples exécutables | Exécuter à la main, dans `$RECETTE`, chaque ligne `carnet …` du guide, dans l'ordre | Chaque commande produit la sortie et le code annoncés | 4 |
| 6 | Test des exemples | `python -m pytest tests/test_guide.py -v` | Tous verts, dont le test d'exécution des exemples | 4 |
| 7 | README | `grep -n "docs/GUIDE.md" README.md` | Lien relatif présent | 5 |
| 8 | Tests et JUnit | `python -m pytest --junitxml=rapports-junit/pytest.xml` | Tous verts | 6 |
| 9 | CI | Onglet « Checks » de la PR | Job `tests` vert, artefact `junit` présent, nombre de tests supérieur à celui de `main` | 6 |
| 10 | Rapport | `ls rapports/05-guide-utilisateur.md` | Présent, titres de `rapports/MODELE.md` | 6 |
| 11 | Périmètre | `git diff --name-only origin/main...HEAD` | Uniquement les fichiers déclarés et `rapports/05-guide-utilisateur.md` | — |
