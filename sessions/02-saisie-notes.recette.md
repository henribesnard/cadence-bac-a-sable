# Recette — Session 02 — Saisie et relecture des notes (ajouter, lister)

Préparation, depuis un clone propre de la branche de la session, sous Python 3.12 :

```bash
python3.12 -m venv /tmp/venv-carnet && . /tmp/venv-carnet/bin/activate
python -m pip install -e ".[dev]"
export RECETTE="$(mktemp -d)"
export CARNET_FICHIER="$RECETTE/notes.json"
```

| N° | Vérification | Commande | Résultat attendu | Critère |
| --- | --- | --- | --- | --- |
| 1 | Relecture à l'identique | `carnet ajouter "  Café — 1er essai  "; echo "code=$?"; carnet lister > "$RECETTE/sortie.txt"; printf '  Café — 1er essai  \n' > "$RECETTE/attendu.txt"; cmp "$RECETTE/sortie.txt" "$RECETTE/attendu.txt" && echo identique` | `Note ajoutée.`, `code=0`, `identique` | 1 |
| 2 | Saut de ligne interne | `rm -f "$CARNET_FICHIER"; carnet ajouter "$(printf 'ligne 1\nligne 2')"; carnet lister` | `ligne 1` puis `ligne 2` | 1 |
| 3 | Ordre de saisie | `rm -f "$CARNET_FICHIER"; carnet ajouter premiere; carnet ajouter deuxieme; carnet lister` | `premiere` puis `deuxieme` | 2 |
| 4 | Carnet vide | `rm -f "$CARNET_FICHIER"; carnet lister; echo "code=$?"` | Aucune ligne avant `code=0` | 2, 4 |
| 5 | Emplacement surchargé | `ls -l "$CARNET_FICHIER"` après la ligne 3 ; `python -c "import json,os; print(json.load(open(os.environ['CARNET_FICHIER'], encoding='utf-8')))"` | Fichier présent, JSON lisible contenant les deux notes | 3, 4 |
| 6 | Emplacement XDG | `env -u CARNET_FICHIER XDG_DATA_HOME="$RECETTE/xdg" carnet ajouter test-xdg; ls "$RECETTE/xdg/carnet/notes.json"` | Fichier créé avec son dossier | 3 |
| 7 | Repli sur `~/.local/share` | `env -u CARNET_FICHIER -u XDG_DATA_HOME HOME="$RECETTE/home" carnet ajouter test-home; ls "$RECETTE/home/.local/share/carnet/notes.json"` | Fichier créé | 3 |
| 8 | Fichier corrompu préservé | `printf 'pas du json' > "$CARNET_FICHIER"; cp "$CARNET_FICHIER" "$RECETTE/avant"; carnet ajouter x; echo "code=$?"; carnet lister; echo "code=$?"; cmp "$CARNET_FICHIER" "$RECETTE/avant" && echo inchange` | Message français sur la sortie d'erreur, `code=1` deux fois, `inchange` | 5 |
| 9 | Argument manquant ou vide | `rm -f "$CARNET_FICHIER"; carnet ajouter; echo "code=$?"; carnet ajouter "   "; echo "code=$?"; carnet lister` | `code=2` deux fois, `carnet lister` n'affiche rien | 6 |
| 10 | Tests et JUnit | `python -m pytest --junitxml=rapports-junit/pytest.xml` | Tous verts ; chaque critère 1 à 6 a au moins un test nommé dans le rapport | 7 |
| 11 | CI | Onglet « Checks » de la PR | Job `tests` vert, artefact `junit` présent, nombre de tests supérieur à celui de `main` | 7 |
| 12 | Rapport | `ls rapports/02-saisie-notes.md` | Présent, titres de `rapports/MODELE.md`, format du stockage décrit | 8 |
| 13 | Périmètre | `git diff --name-only origin/main...HEAD` | Uniquement les fichiers déclarés et `rapports/02-saisie-notes.md` | — |
