# Recette — Session 01 — Socle du paquet carnet et commande --version

Depuis un clone propre de la branche de la session, sous Python 3.12 :

```bash
python3.12 -m venv /tmp/venv-carnet && . /tmp/venv-carnet/bin/activate
python -m pip install -e ".[dev]"
```

| N° | Vérification | Commande | Résultat attendu | Critère |
| --- | --- | --- | --- | --- |
| 1 | Installation avec l'extra `dev` | `python -m pip install -e ".[dev]" && python -m pytest --version` | Installation réussie, pytest disponible | 1 |
| 2 | Version par la commande | `carnet --version; echo "code=$?"` | `carnet 0.1.0` puis `code=0` | 2 |
| 3 | Version par le module | `python -m carnet --version; echo "code=$?"` | `carnet 0.1.0` puis `code=0` | 2 |
| 4 | Source unique de la version | `grep -rn "0\.1\.0" pyproject.toml src/` | Une seule occurrence, dans `pyproject.toml` ; `grep -n "importlib.metadata" src/carnet/*.py` trouve la lecture | 3 |
| 5 | Usage incorrect | `carnet; echo "code=$?"` puis `carnet inconnue; echo "code=$?"` | Message d'usage sur la sortie d'erreur, `code=2` les deux fois | 4 |
| 6 | Aide | `carnet --help; echo "code=$?"` | Aide affichée, `code=0` | 4 |
| 7 | API du module | `python -c "import argparse; from carnet.cli import build_parser, main; assert isinstance(build_parser(), argparse.ArgumentParser); assert callable(main); print('ok')"` | `ok` | 5 |
| 8 | Tests et JUnit | `python -m pytest --junitxml=rapports-junit/pytest.xml && grep -o 'tests="[0-9]*"' rapports-junit/pytest.xml` | Tous verts, `tests="N"` avec N ≥ 3 | 6 |
| 9 | CI | Onglet « Checks » de la PR | Job `tests` vert, artefact `junit` présent | 6 |
| 10 | Rapport | `ls rapports/01-socle.md` | Fichier présent, titres de `rapports/MODELE.md` | 7 |
| 11 | Périmètre | `git diff --name-only origin/main...HEAD` | Uniquement les fichiers déclarés et `rapports/01-socle.md` | — |
