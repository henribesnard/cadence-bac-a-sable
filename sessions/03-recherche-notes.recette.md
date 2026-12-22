# Recette — Session 03 — Recherche des notes (chercher)

Préparation, depuis un clone propre de la branche de la session, sous Python 3.12 :

```bash
python3.12 -m venv /tmp/venv-carnet && . /tmp/venv-carnet/bin/activate
python -m pip install -e ".[dev]"
export RECETTE="$(mktemp -d)"
export CARNET_FICHIER="$RECETTE/notes.json"
carnet ajouter "un café le matin"
carnet ajouter "réunion budget"
carnet ajouter "Café avec Léa"
```

| N° | Vérification | Commande | Résultat attendu | Critère |
| --- | --- | --- | --- | --- |
| 1 | Sous-chaîne, ordre de saisie | `carnet chercher caf; echo "code=$?"` | `un café le matin` puis `Café avec Léa`, `code=0` | 1 |
| 2 | Note unique | `carnet chercher budget` | `réunion budget` seule | 1 |
| 3 | Casse ignorée | `carnet chercher CAFÉ` | Les deux notes contenant « café » | 2 |
| 4 | Accents non normalisés | `carnet chercher cafe; echo "code=$?"` | Aucune ligne avant `code=0` | 2, 3 |
| 5 | Aucun résultat | `carnet chercher introuvable; echo "code=$?"` | Aucune ligne avant `code=0` | 3 |
| 6 | Carnet vide | `CARNET_FICHIER="$RECETTE/vide.json" carnet chercher caf; echo "code=$?"` | Aucune ligne avant `code=0` | 3 |
| 7 | Terme manquant ou vide | `carnet chercher; echo "code=$?"; carnet chercher "  "; echo "code=$?"` | `code=2` deux fois | 4 |
| 8 | Fichier illisible | `printf '{' > "$RECETTE/casse.json"; CARNET_FICHIER="$RECETTE/casse.json" carnet chercher caf; echo "code=$?"` | Message français sur la sortie d'erreur, `code=1` | 5 |
| 9 | Tests et JUnit | `python -m pytest --junitxml=rapports-junit/pytest.xml` | Tous verts ; tests de bout en bout utilisant `carnet ajouter` | 6 |
| 10 | CI | Onglet « Checks » de la PR | Job `tests` vert, artefact `junit` présent, nombre de tests supérieur à celui de `main` | 6 |
| 11 | Rapport | `ls rapports/03-recherche-notes.md` | Présent, titres de `rapports/MODELE.md` | 7 |
| 12 | Périmètre | `git diff --name-only origin/main...HEAD` | Uniquement les fichiers déclarés et `rapports/03-recherche-notes.md` | — |
