# Recette — Session 09 — Numérotation de lister et suppression d'une note (retour 4)

Préparation, depuis un clone propre de la branche de la session, sous Python 3.12 :

```bash
python3.12 -m venv /tmp/venv-carnet && . /tmp/venv-carnet/bin/activate
python -m pip install -e ".[dev]"
export RECETTE="$(mktemp -d)" && cd "$RECETTE"
export CARNET_FICHIER="$RECETTE/notes.json"
carnet ajouter "a"
carnet ajouter "$(printf 'b\nc')"
carnet ajouter "troisième"
```

| N° | Vérification | Commande | Résultat attendu | Critère |
| --- | --- | --- | --- | --- |
| 1 | Liste numérotée | `carnet lister \| od -c \| head -3` | `1. a\n2. b\nc\n3. troisième\n` | 1 |
| 2 | Carnet vide | `CARNET_FICHIER="$RECETTE/vide.json" carnet lister \| wc -c; echo "code=${PIPESTATUS[0]}"` | `0`, `code=0` | 1 |
| 3 | Suppression | `carnet supprimer 2; echo "code=$?"; carnet lister` | `Note 2 supprimée.`, `code=0`, puis `1. a` et `2. troisième` | 2, 3 |
| 4 | Numéro inexistant | `cp notes.json avant.json; carnet supprimer 0; echo "code=$?"; carnet supprimer 3; echo "code=$?"; cmp notes.json avant.json && echo intact` | Deux messages français citant le numéro, `code=1` deux fois, `intact` | 4 |
| 5 | Carnet absent | `CARNET_FICHIER="$RECETTE/absent.json" carnet supprimer 1; echo "code=$?"; ls absent.json` | `code=1`, `absent.json` inexistant | 4 |
| 6 | Usage incorrect | `for a in "" abc 1.5 -1; do carnet supprimer $a; echo "code=$?"; done; cmp notes.json avant.json && echo intact` | `code=2` quatre fois, messages d'usage, `intact` | 5 |
| 7 | Carnet illisible | `printf '{' > casse.json; CARNET_FICHIER="$RECETTE/casse.json" carnet supprimer 1; echo "code=$?"; cat casse.json` | `code=1`, contenu `{` inchangé | 6 |
| 8 | Verrou respecté | `python -c 'import fcntl,time;f=open(".notes.json.lock","a");fcntl.flock(f,fcntl.LOCK_EX);time.sleep(3)' & sleep 0.5; time carnet supprimer 1; wait` | `Note 1 supprimée.` après au moins 2 secondes | 6 |
| 9 | Chercher et exporter sans numéro | `carnet chercher troisième; carnet exporter e.md; grep -c '^[0-9]\+\. ' e.md` | `troisième` sans préfixe ; `0` | 7 |
| 10 | Tests conservés | `for f in tests/test_*.py; do echo "$f $(git show origin/main:$f 2>/dev/null \| grep -c '^def test_') $(grep -c '^def test_' $f)"; done` (dans le clone) | Deuxième nombre ≥ premier pour chaque fichier | 7 |
| 11 | Guide | `grep -n "carnet supprimer" docs/GUIDE.md; grep -n "^# 1\. " docs/GUIDE.md; python -m pytest tests/test_guide.py -q` | Section et exemples présents, sorties numérotées, tests verts | 8 |
| 12 | Version | `carnet --version; grep '^version' pyproject.toml; grep VERSION_ATTENDUE tests/test_version.py \| head -1` | `carnet 0.2.0`, `version = "0.2.0"`, `"0.2.0"` | 9 |
| 13 | Reproduction | Rapport : sortie du test du retour 4 sur `9274fc8` puis sur la branche | Échec puis succès | 10 |
| 14 | Tests, JUnit et CI | `python -m pytest --junitxml=rapports-junit/pytest.xml` ; onglet « Checks » de la PR | Tous verts ; artefact `junit` présent, plus de tests que sur `main` | 11 |
| 15 | Rapport | `ls rapports/09-supprimer-note.md` | Présent, titres de `rapports/MODELE.md` | 12 |
| 16 | Périmètre | `git diff --name-only origin/main...HEAD` | Uniquement les fichiers déclarés et le rapport | — |
