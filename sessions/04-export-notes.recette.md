# Recette — Session 04 — Export des notes en Markdown (exporter)

Préparation, depuis un clone propre de la branche de la session, sous Python 3.12 :

```bash
python3.12 -m venv /tmp/venv-carnet && . /tmp/venv-carnet/bin/activate
python -m pip install -e ".[dev]"
export RECETTE="$(mktemp -d)"
export CARNET_FICHIER="$RECETTE/notes.json"
carnet ajouter "Première note"
carnet ajouter "$(printf 'Deuxième\nsur deux lignes')"
```

Fichier attendu pour les lignes 1 et 2 :

```bash
printf '# Carnet de notes\n\n## Note 1\n\nPremière note\n\n## Note 2\n\nDeuxième\nsur deux lignes\n' > "$RECETTE/attendu.md"
```

| N° | Vérification | Commande | Résultat attendu | Critère |
| --- | --- | --- | --- | --- |
| 1 | Export complet | `carnet exporter "$RECETTE/export.md"; echo "code=$?"` | Message citant le chemin, `code=0` | 1 |
| 2 | Structure exacte | `cmp "$RECETTE/export.md" "$RECETTE/attendu.md" && echo conforme` | `conforme` | 1, 2 |
| 3 | Carnet vide | `CARNET_FICHIER="$RECETTE/vide.json" carnet exporter "$RECETTE/vide.md"; cat "$RECETTE/vide.md"` | Seule la ligne `# Carnet de notes` | 3 |
| 4 | Écrasement | `echo ancien > "$RECETTE/export.md"; carnet exporter "$RECETTE/export.md"; cmp "$RECETTE/export.md" "$RECETTE/attendu.md" && echo ecrase` | `ecrase` | 4 |
| 5 | Chemin manquant | `carnet exporter; echo "code=$?"` | `code=2` | 4 |
| 6 | Dossier absent | `carnet exporter "$RECETTE/absent/x.md"; echo "code=$?"; ls "$RECETTE/absent"` | Message français, `code=1`, dossier `absent` inexistant | 5 |
| 7 | Stockage illisible | `printf '{' > "$RECETTE/casse.json"; CARNET_FICHIER="$RECETTE/casse.json" carnet exporter "$RECETTE/y.md"; echo "code=$?"; ls "$RECETTE/y.md"` | Message français, `code=1`, `y.md` inexistant | 5 |
| 8 | Tests et JUnit | `python -m pytest --junitxml=rapports-junit/pytest.xml` | Tous verts | 6 |
| 9 | CI | Onglet « Checks » de la PR | Job `tests` vert, artefact `junit` présent, nombre de tests supérieur à celui de `main` | 6 |
| 10 | Rapport | `ls rapports/04-export-notes.md` | Présent, titres de `rapports/MODELE.md` | 7 |
| 11 | Périmètre | `git diff --name-only origin/main...HEAD` | Uniquement les fichiers déclarés et `rapports/04-export-notes.md` | — |
