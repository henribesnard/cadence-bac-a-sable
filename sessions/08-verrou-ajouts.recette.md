# Recette — Session 08 — Verrou du carnet pour les ajouts simultanés (retour 2)

Préparation, depuis un clone propre de la branche de la session, sous Python 3.12 et Linux :

```bash
python3.12 -m venv /tmp/venv-carnet && . /tmp/venv-carnet/bin/activate
python -m pip install -e ".[dev]"
export RECETTE="$(mktemp -d)" && cd "$RECETTE"
export CARNET_FICHIER="$RECETTE/notes.json"
```

| N° | Vérification | Commande | Résultat attendu | Critère |
| --- | --- | --- | --- | --- |
| 1 | Étapes du retour 2 (×4) | `for r in 1 2 3 4; do rm -f notes.json; for i in $(seq 1 30); do carnet ajouter "note $i" >/dev/null & done; wait; python -c 'import json;print(len(json.load(open("notes.json"))))'; done` | `30` quatre fois | 1 |
| 2 | Attente derrière un verrou | `python -c 'import fcntl,time;f=open(".notes.json.lock","a");fcntl.flock(f,fcntl.LOCK_EX);time.sleep(3)' & sleep 0.5; time carnet ajouter "attendue"; wait` | `Note ajoutée.`, durée réelle d'au moins 2 secondes | 2 |
| 3 | Délai dépassé | `cp notes.json avant.json; python -c 'import fcntl,time;f=open(".notes.json.lock","a");fcntl.flock(f,fcntl.LOCK_EX);time.sleep(15)' & sleep 0.5; carnet ajouter "trop tard"; echo "code=$?"; cmp notes.json avant.json && echo intact; wait` | Message français après environ 10 s, `code=1`, `intact` | 3 |
| 4 | Fichier de verrou | `ls -A "$RECETTE"` | `.notes.json.lock` présent, aucun `.tmp` | 4 |
| 5 | Lectures non bloquées | `python -c 'import fcntl,time;f=open(".notes.json.lock","a");fcntl.flock(f,fcntl.LOCK_EX);time.sleep(5)' & sleep 0.5; timeout 3 carnet lister >/dev/null; echo "l=$?"; timeout 3 carnet chercher note >/dev/null; echo "c=$?"; timeout 3 carnet exporter x.md; echo "e=$?"; wait` | `l=0`, `c=0`, `e=0` | 5 |
| 6 | Verrou impossible | `mkdir v && echo '[]' > v/notes.json && mkdir v/.notes.json.lock; CARNET_FICHIER="$RECETTE/v/notes.json" carnet ajouter "x"; echo "code=$?"; cat v/notes.json` | Message français, `code=1`, contenu `[]` inchangé | 6 |
| 7 | Fonction publique | `grep -n "def " src/carnet/storage.py` dans le clone, puis lecture de sa docstring et de `add_note` | Une fonction publique documentée, appelée par `add_note` | 7 |
| 8 | Tests existants conservés | `git diff origin/main...HEAD -- tests/test_storage.py \| grep -E '^-def test\|skip\('` | Aucune ligne | 4 |
| 9 | Reproduction | Rapport : sortie du test déterministe sur `9274fc8` puis sur la branche | Échec puis succès | 8 |
| 10 | Tests, JUnit et CI | `python -m pytest --junitxml=rapports-junit/pytest.xml` ; onglet « Checks » de la PR | Tous verts ; artefact `junit` présent, plus de tests que sur `main` | 9 |
| 11 | Rapport | `ls rapports/08-verrou-ajouts.md` | Présent, titres de `rapports/MODELE.md` | 10 |
| 12 | Périmètre | `git diff --name-only origin/main...HEAD` | Uniquement les fichiers déclarés et le rapport | — |
