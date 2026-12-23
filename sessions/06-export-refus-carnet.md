---
numero: "06"
titre: Refus d'un export vers le fichier du carnet (retour 1)
phase: "D"
depend_de: ["04", "05"]
environnement: CLOUD
complexite: 1
fichiers_declares:
  - src/carnet/cli.py
  - src/carnet/export.py
  - tests/test_exporter.py
  - docs/GUIDE.md
criteres:
  1: "`carnet exporter CHEMIN` renvoie le code 1 avec un message en français sur la sortie d'erreur, et le carnet reste identique octet pour octet, quand `CHEMIN` désigne le carnet : même chemin textuel, chemin relatif ou avec `..`, lien symbolique vers le carnet, ou lien physique vers le carnet (`os.path.samefile`)"
  2: "Quand le carnet n'existe pas encore, `carnet exporter` vers son chemin renvoie le code 1 et ne crée aucun fichier à cet emplacement"
  3: "Après les étapes du retour 1 (deux `carnet ajouter`, puis `carnet exporter` vers `CARNET_FICHIER`), `carnet lister` renvoie le code 0 et affiche les deux notes"
  4: "Un export vers tout autre chemin garde le comportement de la session 04 (code 0, fichier existant écrasé) ; aucun test existant de `tests/test_exporter.py` n'est supprimé, désactivé ou marqué `skip`"
  5: "Un test pytest rejoue les étapes du retour 1 ; le rapport montre qu'il échoue sur le code de `9274fc8` et passe après le correctif (commande et sortie)"
  6: "La section `carnet exporter` de `docs/GUIDE.md` décrit le refus avec un exemple suivi de `# code de sortie : 1`, rejoué avec succès par `tests/test_guide.py`"
  7: "Chaque critère de 1 à 4 est couvert par au moins un test pytest ; CI verte avec l'artefact `junit`"
  8: "Rapport `rapports/06-export-refus-carnet.md` poussé, rédigé d'après `rapports/MODELE.md`"
recette: sessions/06-export-refus-carnet.recette.md
---

# Session 06 — Refus d'un export vers le fichier du carnet (retour 1)

## Objectif

Corriger le **retour 1** de `spec/retours-01.md` (défaut majeur, constaté sur `9274fc8`) :
`carnet exporter` vers le fichier de stockage lui-même remplace le JSON par le Markdown de
l'export, et toutes les notes deviennent illisibles par l'outil. Attendu du retour : « un
refus (code 1/2 avec message) ou un avertissement quand CHEMIN est le fichier de stockage ;
au minimum le carnet reste lisible ».

Choix retenu (critique v2, hypothèse Q16) : **refus avec le code 1**.

## Périmètre

- `src/carnet/cli.py`, fonction `run_exporter` : avant toute écriture, comparer la
  destination au chemin du carnet donné par `storage.notes_path()` :
  - refus si `Path(chemin).resolve()` est égal à `storage.notes_path().resolve()` (liens
    symboliques suivis, `..` et chemin relatif normalisés) — vaut aussi quand le carnet
    n'existe pas encore ;
  - refus si les deux fichiers existent et que `os.path.samefile` les dit identiques
    (lien physique) ;
  - message en français sur la sortie d'erreur, par `report_error`, qui cite `CHEMIN` et
    dit qu'il s'agit du fichier du carnet ; code 1 ; aucun fichier écrit ni créé.
- `src/carnet/export.py` : seulement si une fonction pure d'aide y trouve mieux sa place.
- `tests/test_exporter.py` : nouveaux tests pour chaque cas du critère 1, le carnet absent
  (critère 2) et la reproduction du retour 1 (critères 3 et 5). Le critère 4 de la session
  04 (« un fichier existant à `CHEMIN` est écrasé ») reste vrai pour tout autre chemin.
- `docs/GUIDE.md`, section `carnet exporter` : une phrase et un exemple de refus
  (`# code de sortie : 1`) dans la convention décrite en tête de `tests/test_guide.py`.
  L'exemple ne doit pas casser le rejeu : le guide n'utilise pas `CARNET_FICHIER` défini
  par le test ; utiliser par exemple `CARNET_FICHIER=travail.json carnet exporter travail.json`.

## Hors périmètre

- Écriture atomique de l'export (session 07), verrou (session 08), `supprimer` (session 09).
- Toute autre protection (refus d'écraser un fichier qui n'est pas un export, confirmation).
- Modification de `src/carnet/storage.py`, de `tests/test_guide.py` ou de la CI.

## Notes

- Reproduction attendue sur `9274fc8` : le test du retour 1 obtient le code 0 et un
  `carnet lister` en code 1 ; il doit échouer sur ce commit (vérifier par
  `git stash` ou une copie de travail de `9274fc8`) et passer après correctif.
- Un lien physique se crée dans un test par `os.link` ; un lien symbolique par
  `os.symlink`, tous deux dans `tmp_path`.
