# Recette — Session 06 — Refus d'un export vers le fichier du carnet (retour 1)

Préparation, depuis un clone propre de la branche de la session, sous Python 3.12 :

```bash
python3.12 -m venv /tmp/venv-carnet && . /tmp/venv-carnet/bin/activate
python -m pip install -e ".[dev]"
export RECETTE="$(mktemp -d)" && cd "$RECETTE"
export CARNET_FICHIER="$RECETTE/notes.json"
carnet ajouter "note précieuse 1"
carnet ajouter "note précieuse 2"
cp notes.json avant.json
```

| N° | Vérification | Commande | Résultat attendu | Critère |
| --- | --- | --- | --- | --- |
| 1 | Étapes du retour 1 | `carnet exporter "$RECETTE/notes.json"; echo "code=$?"; cmp notes.json avant.json && echo intact; carnet lister` | Message français sur la sortie d'erreur, `code=1`, `intact`, puis les deux notes | 1, 3 |
| 2 | Chemin relatif et `..` | `mkdir -p sous; carnet exporter notes.json; echo "code=$?"; carnet exporter sous/../notes.json; echo "code=$?"; cmp notes.json avant.json && echo intact` | `code=1` deux fois, `intact` | 1 |
| 3 | Lien symbolique | `ln -s notes.json lien.md; carnet exporter lien.md; echo "code=$?"; cmp notes.json avant.json && echo intact` | `code=1`, `intact` | 1 |
| 4 | Lien physique | `ln notes.json dur.md; carnet exporter dur.md; echo "code=$?"; cmp notes.json avant.json && echo intact` | `code=1`, `intact` | 1 |
| 5 | Carnet absent | `CARNET_FICHIER="$RECETTE/neuf.json" carnet exporter "$RECETTE/neuf.json"; echo "code=$?"; ls neuf.json` | `code=1`, `neuf.json` inexistant | 2 |
| 6 | Autre chemin inchangé | `echo ancien > autre.md; carnet exporter autre.md; echo "code=$?"; head -1 autre.md` | `code=0`, `# Carnet de notes` | 4 |
| 7 | Tests existants conservés | `git diff origin/main...HEAD -- tests/test_exporter.py \| grep -E '^-def test\|skip'` | Aucune ligne | 4 |
| 8 | Reproduction | Rapport, section « Critères d'acceptation » : sortie du test du retour 1 sur `9274fc8` puis sur la branche | Échec puis succès | 5 |
| 9 | Guide | `grep -n "code de sortie : 1" docs/GUIDE.md; python -m pytest tests/test_guide.py -q` | Un exemple de refus dans la section `carnet exporter`, tests verts | 6 |
| 10 | Tests et JUnit | `python -m pytest --junitxml=rapports-junit/pytest.xml` | Tous verts | 7 |
| 11 | CI | Onglet « Checks » de la PR | Job vert, artefact `junit` présent, nombre de tests supérieur à celui de `main` | 7 |
| 12 | Rapport | `ls rapports/06-export-refus-carnet.md` | Présent, titres de `rapports/MODELE.md` | 8 |
| 13 | Périmètre | `git diff --name-only origin/main...HEAD` | Uniquement les fichiers déclarés et le rapport | — |
