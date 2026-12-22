---
numero: "02"
titre: Saisie et relecture des notes (ajouter, lister)
phase: "B"
depend_de: ["01"]
environnement: CLOUD
complexite: 2
fichiers_declares:
  - src/carnet/cli.py
  - src/carnet/storage.py
  - tests/conftest.py
  - tests/test_storage.py
  - tests/test_ajouter_lister.py
criteres:
  1: "Après `carnet ajouter \"texte\"` (code 0), `carnet lister` affiche ce texte octet pour octet, y compris accents, espaces de début et de fin et sauts de ligne internes"
  2: "`carnet lister` affiche toutes les notes dans l'ordre de saisie, chacune suivie d'un saut de ligne ; un carnet vide produit une sortie vide et le code 0"
  3: "Le fichier est lu et écrit à l'emplacement donné par `CARNET_FICHIER`, sinon `$XDG_DATA_HOME/carnet/notes.json`, sinon `~/.local/share/carnet/notes.json` ; le dossier parent est créé s'il manque"
  4: "Le fichier de stockage est du JSON UTF-8 ; un fichier absent vaut carnet vide"
  5: "Un fichier illisible ou au JSON invalide fait renvoyer le code 1 avec un message en français sur la sortie d'erreur, et le fichier reste identique octet pour octet"
  6: "`carnet ajouter` sans argument renvoie le code 2 ; un texte vide ou fait seulement d'espaces est refusé avec le code 2 et aucune note n'est enregistrée"
  7: "Chaque critère de 1 à 6 est couvert par au moins un test pytest ; CI verte avec l'artefact `junit`"
  8: "Rapport `rapports/02-saisie-notes.md` poussé, rédigé d'après `rapports/MODELE.md`"
recette: sessions/02-saisie-notes.recette.md
---

# Session 02 — Saisie et relecture des notes (ajouter, lister)

## Objectif

Couvrir l'exigence **E2 — Saisie des notes** (`spec/SPECIFICATION.md`) : « une note saisie
avec `carnet ajouter` est relue à l'identique ». Selon la décision du porteur sur Q2
(`decisions/2026-12-22-q2-qu-est-ce-qu-une-note-et-comment-la-relit-on-pour.md`, option A),
une note est un **texte libre seul**, saisi **en argument**, et relu par une nouvelle
commande **`carnet lister`** livrée dans cette session.

## Périmètre

- `src/carnet/storage.py` : module de stockage réutilisé par les sessions 03 et 04.
  - Emplacement (hypothèse Q3) : `CARNET_FICHIER` s'il est défini et non vide ; sinon
    `$XDG_DATA_HOME/carnet/notes.json` si `XDG_DATA_HOME` est défini et non vide ; sinon
    `~/.local/share/carnet/notes.json`.
  - Format : JSON UTF-8 (`ensure_ascii=False`), liste ordonnée d'objets `{"texte": "..."}`.
    Le format exact est consigné dans le rapport pour les sessions suivantes.
  - Lecture : fichier absent = liste vide ; fichier illisible ou JSON invalide ou structure
    inattendue = exception dédiée (par exemple `StorageError`) que la CLI traduit en
    message français et code 1. Le fichier n'est jamais réécrit dans ce cas.
  - Écriture : création du dossier parent si besoin ; écriture dans un fichier temporaire
    du même dossier puis `os.replace`, pour ne jamais laisser un fichier à moitié écrit.
  - Fonctions publiques minimales : `load_notes() -> list[str]`, `add_note(texte: str)`.
- `src/carnet/cli.py` : sous-commandes
  - `carnet ajouter TEXTE` : un seul argument positionnel (le texte, tel que reçu, sans
    `strip`) ; texte vide ou blanc seulement → erreur d'usage (code 2) ; succès → message
    « Note ajoutée. » sur la sortie standard, code 0 ;
  - `carnet lister` : écrit chaque note telle quelle suivie de `\n`, dans l'ordre de saisie,
    sur la sortie standard.
- Tests de bout en bout par `subprocess` et par `main([...])`, avec `CARNET_FICHIER` pointant
  vers `tmp_path` (fixture de `tests/conftest.py`) ; les tests d'emplacement par défaut
  fixent `HOME` et `XDG_DATA_HOME` vers `tmp_path` et retirent `CARNET_FICHIER`.

## Hors périmètre

- Saisie par l'entrée standard ou par un éditeur (écartée par la décision Q2).
- Date, identifiant, étiquettes, suppression ou modification de notes (hypothèse Q9).
- `carnet chercher` (session 03), `carnet exporter` (session 04), guide (session 05).

## Notes

- Ne pas modifier `pyproject.toml` (fichier de la session 01) : aucune dépendance n'est
  nécessaire.
- Un test vérifie l'identité avec un texte comme `"  Café — 1er essai\nligne 2  "`.
