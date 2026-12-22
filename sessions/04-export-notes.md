---
numero: "04"
titre: Export des notes en Markdown (exporter)
phase: "B"
depend_de: ["02", "03"]
environnement: CLOUD
complexite: 1
fichiers_declares:
  - src/carnet/cli.py
  - src/carnet/export.py
  - tests/test_exporter.py
criteres:
  1: "`carnet exporter CHEMIN` écrit en UTF-8 un fichier Markdown qui contient toutes les notes du carnet, renvoie le code 0 et affiche le chemin écrit"
  2: "Le fichier commence par la ligne `# Carnet de notes`, puis une section `## Note N` par note (N de 1 au nombre de notes) dans l'ordre de saisie, suivie du texte exact de la note"
  3: "Un carnet vide produit un fichier qui contient seulement le titre `# Carnet de notes`"
  4: "Un fichier existant à `CHEMIN` est écrasé ; `CHEMIN` manquant renvoie le code 2"
  5: "Un dossier parent inexistant ou un stockage illisible fait renvoyer le code 1 avec un message en français sur la sortie d'erreur, sans créer de fichier"
  6: "Chaque critère de 1 à 5 est couvert par au moins un test pytest ; CI verte avec l'artefact `junit`"
  7: "Rapport `rapports/04-export-notes.md` poussé, rédigé d'après `rapports/MODELE.md`"
recette: sessions/04-export-notes.recette.md
---

# Session 04 — Export des notes en Markdown (exporter)

## Objectif

Couvrir l'exigence **E4 — Export des notes** (`spec/SPECIFICATION.md`, dépend d'E2 et
E3) : « `carnet exporter` écrit un fichier Markdown avec toutes les notes ».

## Périmètre

- `src/carnet/export.py` : fonction pure `render_markdown(notes: list[str]) -> str`
  (hypothèse Q5) :

  ```markdown
  # Carnet de notes

  ## Note 1

  texte exact de la première note

  ## Note 2

  texte exact de la deuxième note
  ```

  Le texte de la note est recopié sans échappement ni `strip` ; le fichier se termine par
  un saut de ligne.
- `src/carnet/cli.py` : sous-commande `carnet exporter CHEMIN` (argument positionnel
  obligatoire) ; écriture UTF-8 qui écrase un fichier existant ; message « Notes exportées
  dans CHEMIN. » sur la sortie standard ; dossier parent absent ou erreur d'écriture →
  code 1 et message français ; aucune création de dossier.
- Tests unitaires de `render_markdown` et tests de bout en bout (notes créées par
  `carnet ajouter`, accents et saut de ligne interne compris).

## Hors périmètre

- Autres formats (PDF, HTML), filtrage de l'export par `chercher`, métadonnées.
- Modification de `src/carnet/storage.py` ou `src/carnet/search.py`.
- Guide utilisateur (session 05).

## Notes

La dépendance à la session 03 reprend celle de la spécification (E4 dépend d'E2 et E3) ;
elle évite aussi deux PR concurrentes sur `src/carnet/cli.py`.
