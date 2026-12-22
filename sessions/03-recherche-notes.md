---
numero: "03"
titre: Recherche des notes (chercher)
phase: "B"
depend_de: ["02"]
environnement: CLOUD
complexite: 1
fichiers_declares:
  - src/carnet/cli.py
  - src/carnet/search.py
  - tests/test_chercher.py
criteres:
  1: "`carnet chercher MOT` affiche exactement les notes qui contiennent `MOT` comme sous-chaîne, dans l'ordre de saisie, au même format que `carnet lister`"
  2: "La recherche ignore la casse par `str.casefold` : `carnet chercher CAFÉ` trouve la note « un café » ; elle ne normalise pas les accents : `carnet chercher cafe` ne la trouve pas"
  3: "Aucune note trouvée ou carnet vide : sortie standard vide et code 0"
  4: "`carnet chercher` sans terme ou avec un terme vide ou fait seulement d'espaces renvoie le code 2"
  5: "Un fichier de stockage illisible fait renvoyer le code 1 avec un message en français sur la sortie d'erreur"
  6: "Chaque critère de 1 à 5 est couvert par au moins un test pytest dont les notes sont créées avec `carnet ajouter` ; CI verte avec l'artefact `junit`"
  7: "Rapport `rapports/03-recherche-notes.md` poussé, rédigé d'après `rapports/MODELE.md`"
recette: sessions/03-recherche-notes.recette.md
---

# Session 03 — Recherche des notes (chercher)

## Objectif

Couvrir l'exigence **E3 — Recherche des notes** (`spec/SPECIFICATION.md`) : « `carnet
chercher` rend les notes qui contiennent le mot cherché ».

La spécification déclare E3 dépendante d'E1 seule ; la critique (contradiction, Q10) a
retenu de planifier E3 **après E2** : les tests créent leurs notes avec `carnet ajouter` et
la recherche lit le stockage livré par la session 02 (`src/carnet/storage.py`).

## Périmètre

- `src/carnet/search.py` : fonction pure `search_notes(notes: list[str], terme: str) ->
  list[str]` (sous-chaîne, `casefold` des deux côtés, ordre conservé).
- `src/carnet/cli.py` : sous-commande `carnet chercher TERME` (un seul argument
  positionnel, hypothèse Q4) ; affichage identique à `carnet lister` (chaque note telle
  quelle suivie de `\n`) ; erreurs de stockage traduites en code 1 comme en session 02.
- Tests unitaires de `search_notes` et tests de bout en bout de la commande.

## Hors périmètre

- Plusieurs termes, mot entier, expressions régulières, normalisation des accents (suites).
- Modification de `src/carnet/storage.py` : si un manque y apparaît, le déclarer dans le
  rapport plutôt que d'élargir le périmètre.
- `carnet exporter` (session 04), guide (session 05).
