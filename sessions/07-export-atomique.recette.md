# Recette — Session 07 — Écriture atomique de l'export (retour 3)

Préparation, depuis un clone propre de la branche de la session, sous Python 3.12 et Linux :

```bash
python3.12 -m venv /tmp/venv-carnet && . /tmp/venv-carnet/bin/activate
python -m pip install -e ".[dev]"
export RECETTE="$(mktemp -d)" && cd "$RECETTE"
export CARNET_FICHIER="$RECETTE/notes.json"
for i in $(seq 1 2000); do echo "{\"texte\": \"note numéro $i avec un peu de texte pour grossir l'export\"}"; done \
  | python -c 'import sys,json; print(json.dumps([json.loads(l) for l in sys.stdin], ensure_ascii=False))' > notes.json
printf 'CONTENU IMPORTANT\n' > export.md && cp export.md avant.md
```

| N° | Vérification | Commande | Résultat attendu | Critère |
| --- | --- | --- | --- | --- |
| 1 | Étapes du retour 3 | `( ulimit -f 4 ; carnet exporter export.md ); echo "code=$?"; cmp export.md avant.md && echo intact` | Message français, `code=1`, `intact` (ancien contenu conservé) | 1 |
| 2 | Aucun reste | `ls -A "$RECETTE"` | Seulement `avant.md`, `export.md`, `notes.json` : aucun `.tmp` | 2 |
| 3 | Destination absente | `( ulimit -f 4 ; carnet exporter neuf.md ); ls neuf.md` | `neuf.md` inexistant | 2 |
| 4 | Export réussi et droits | `rm -f ok.md; (umask 022; carnet exporter ok.md); stat -c %a ok.md; head -1 ok.md` | `644`, `# Carnet de notes` | 3 |
| 5 | Droits restreints | `rm -f prive.md; (umask 077; carnet exporter prive.md); stat -c %a prive.md` | `600` | 3 |
| 6 | Lien symbolique | `echo x > cible.md; ln -s cible.md lien.md; carnet exporter lien.md; test -L lien.md && head -1 cible.md` | `# Carnet de notes` (le lien reste un lien) | 4 |
| 7 | Dossier | `mkdir dossier.md; carnet exporter dossier.md; echo "code=$?"` | Message français, `code=1` | 5 |
| 8 | Tube nommé | `mkfifo tube.md; timeout 10 carnet exporter tube.md; echo "code=$?"` | Message français, `code=1` (pas `124`) | 5 |
| 9 | Non-régression 04 et 06 | `python -m pytest tests/test_exporter.py -q` ; `git diff origin/main...HEAD -- tests/ \| grep -E '^-def test\|skip\('` | Tests verts ; aucune ligne hors `skipif` POSIX justifié | 6 |
| 10 | Reproduction | Rapport : sortie du test du retour 3 sur `9274fc8` puis sur la branche | Échec puis succès | 7 |
| 11 | Guide | `grep -n -i "remplac" docs/GUIDE.md; python -m pytest tests/test_guide.py -q` | Phrase présente dans la section `carnet exporter`, tests verts | 8 |
| 12 | Tests, JUnit et CI | `python -m pytest --junitxml=rapports-junit/pytest.xml` ; onglet « Checks » de la PR | Tous verts ; artefact `junit` présent, plus de tests que sur `main` | 9 |
| 13 | Rapport | `ls rapports/07-export-atomique.md` | Présent, titres de `rapports/MODELE.md` | 10 |
| 14 | Périmètre | `git diff --name-only origin/main...HEAD` | Uniquement les fichiers déclarés et le rapport | — |
