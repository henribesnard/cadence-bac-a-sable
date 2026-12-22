---
numero: "05"
titre: Guide utilisateur du carnet
phase: "C"
depend_de: ["02", "03", "04"]
environnement: CLOUD
complexite: 1
fichiers_declares:
  - docs/GUIDE.md
  - README.md
  - tests/test_guide.py
criteres:
  1: "`docs/GUIDE.md`, en français, contient une section par sous-commande (`ajouter`, `lister`, `chercher`, `exporter`) et l'option `--version`, chacune avec au moins un bloc de code montrant `carnet <commande>`"
  2: "`tests/test_guide.py` lit les sous-commandes déclarées par `build_parser()` et échoue si l'une d'elles n'a pas de section et d'exemple `carnet <commande>` dans `docs/GUIDE.md`"
  3: "Le guide décrit l'installation (`python -m pip install -e .`), l'emplacement du fichier de notes et la variable `CARNET_FICHIER`, et les codes de sortie 0, 1 et 2"
  4: "Chaque exemple du guide, exécuté dans un répertoire temporaire avec `CARNET_FICHIER` défini, renvoie le code indiqué par le guide ; un test pytest le vérifie"
  5: "`README.md` présente le projet en une phrase et renvoie vers `docs/GUIDE.md` par un lien relatif"
  6: "CI verte avec l'artefact `junit` ; rapport `rapports/05-guide-utilisateur.md` poussé, rédigé d'après `rapports/MODELE.md`"
recette: sessions/05-guide-utilisateur.recette.md
---

# Session 05 — Guide utilisateur du carnet

## Objectif

Couvrir l'exigence **E5 — Guide utilisateur** (`spec/SPECIFICATION.md`) : « le guide décrit
chaque commande avec un exemple ».

La spécification déclare E5 dépendante d'E1 seule ; la critique (contradiction, Q11) a
retenu de planifier E5 **en dernier**, après les sessions 02, 03 et 04, pour que le guide
couvre toutes les commandes, y compris `carnet lister` ajoutée par la décision Q2.

## Périmètre

- `docs/GUIDE.md` (hypothèse Q6) : installation, `carnet --version`, `carnet ajouter`,
  `carnet lister`, `carnet chercher`, `carnet exporter`, emplacement du stockage
  (`CARNET_FICHIER`, `XDG_DATA_HOME`, repli `~/.local/share/carnet/notes.json`), codes de
  sortie, comportement en cas de fichier illisible. Chaque section a un bloc ```` ```bash ````
  avec au moins une ligne commençant par `carnet <commande>` et la sortie attendue.
- `tests/test_guide.py` :
  - extrait les noms des sous-commandes de `build_parser()` (sous-parseurs `argparse`) et
    vérifie pour chacune la présence d'un titre de section et d'une ligne d'exemple
    `carnet <commande>` dans un bloc de code ; ainsi une commande ajoutée plus tard sans
    documentation fait échouer la CI ;
  - exécute les lignes d'exemple `carnet …` des blocs de code dans l'ordre, avec
    `CARNET_FICHIER` et le répertoire courant dans `tmp_path`, et vérifie leur code de
    sortie (0 sauf mention contraire explicite dans le guide).
- `README.md` : une phrase de présentation et un lien `docs/GUIDE.md`.

## Hors périmètre

- Toute modification du code sous `src/` : un écart entre le guide et le comportement est
  signalé dans le rapport, pas corrigé ici.
- Traduction, page de manuel, site de documentation.
