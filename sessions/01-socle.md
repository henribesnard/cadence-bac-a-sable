---
numero: "01"
titre: Socle du paquet carnet et commande --version
phase: "A"
environnement: CLOUD
complexite: 1
fichiers_declares:
  - pyproject.toml
  - .gitignore
  - src/carnet/__init__.py
  - src/carnet/__main__.py
  - src/carnet/cli.py
  - tests/conftest.py
  - tests/test_version.py
criteres:
  1: "`python -m pip install -e \".[dev]\"` réussit depuis un nouveau clone sous Python 3.12 et installe pytest"
  2: "`carnet --version` et `python -m carnet --version` affichent exactement `carnet 0.1.0` et renvoient le code 0"
  3: "La version `0.1.0` n'est écrite qu'une seule fois, dans `pyproject.toml`, et le code la lit par `importlib.metadata.version(\"carnet\")`"
  4: "`carnet` sans sous-commande ou avec une sous-commande inconnue renvoie le code 2 ; `carnet --help` renvoie le code 0"
  5: "`src/carnet/cli.py` expose `build_parser()` qui renvoie l'analyseur `argparse` et `main(argv=None)` qui renvoie un code de sortie entier"
  6: "`python -m pytest --junitxml=rapports-junit/pytest.xml` passe avec au moins 3 tests ; CI verte avec l'artefact `junit`"
  7: "Rapport `rapports/01-socle.md` poussé, rédigé d'après `rapports/MODELE.md`"
recette: sessions/01-socle.recette.md
---

# Session 01 — Socle du paquet carnet et commande --version

## Objectif

Couvrir l'exigence **E1 — Socle du carnet** (`spec/SPECIFICATION.md`) : un paquet Python
installable, une commande `carnet` et son option `--version`. Cette session pose aussi le
squelette de l'interface en ligne de commande sur lequel les sessions 02 à 05 s'appuient.

## Périmètre

- `pyproject.toml` : nom `carnet`, version `0.1.0`, `requires-python = ">=3.12"`, disposition
  `src/`, point d'entrée `carnet = "carnet.cli:main"` dans `[project.scripts]`, extra
  `dev` contenant `pytest`. Le système de construction est `setuptools` (déclaré dans
  `[build-system]`) ; la borne minimale de version se vérifie dans la documentation
  officielle de setuptools pour la prise en charge de `pyproject.toml` (sinon : `non vérifié`).
- Aucune dépendance d'exécution : bibliothèque standard uniquement (`argparse`,
  `importlib.metadata`).
- `src/carnet/cli.py` :
  - `build_parser()` construit l'analyseur `argparse` avec `prog="carnet"`, une option
    `--version` (`action="version"`, texte `carnet <version>`) et des sous-parseurs
    (`add_subparsers(dest="commande", required=True)`), vides à ce stade ;
  - `main(argv=None) -> int` analyse les arguments et renvoie le code de sortie ; le point
    d'entrée appelle `sys.exit(main())` ou équivalent.
- `src/carnet/__main__.py` permet `python -m carnet`.
- Conventions transverses (hypothèse Q8 de la critique) : messages en français sur la sortie
  d'erreur, code 0 en cas de succès, 1 pour une erreur d'exécution, 2 pour un usage
  incorrect (comportement par défaut d'`argparse`).
- `tests/conftest.py` : fixture qui fixe `CARNET_FICHIER` vers un fichier d'un répertoire
  temporaire (`tmp_path`) pour tous les tests, afin qu'aucun test ne touche au carnet réel
  (la variable est exploitée à partir de la session 02).
- `.gitignore` : environnements virtuels, caches Python, `*.egg-info`, `rapports-junit/`.

## Hors périmètre

- Stockage et commandes `ajouter`, `lister`, `chercher`, `exporter` (sessions 02 à 04).
- Guide utilisateur et `README.md` (session 05).
- Toute modification de `.github/workflows/` (interdite aux agents ; la CI existante
  convient : elle installe `.[dev]` et publie l'artefact `junit`).

## Notes

- Les tests appellent la commande installée par `subprocess` (`carnet --version`,
  `sys.executable -m carnet`) et `main([...])` directement (capture de `SystemExit` pour
  `--version` et `--help`).
