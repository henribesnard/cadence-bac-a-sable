---
numero: "09"
titre: Numérotation de lister et suppression d'une note (retour 4)
phase: "D"
depend_de: ["08"]
environnement: CLOUD
complexite: 2
fichiers_declares:
  - src/carnet/cli.py
  - src/carnet/storage.py
  - tests/test_supprimer.py
  - tests/test_ajouter_lister.py
  - tests/test_chercher.py
  - tests/test_exporter.py
  - tests/test_guide.py
  - tests/test_version.py
  - docs/GUIDE.md
  - pyproject.toml
criteres:
  1: "`carnet lister` écrit chaque note sous la forme `N. texte` (numéro de position à partir de 1, point, espace, texte exact) dans l'ordre de saisie ; pour les notes `a` puis `b` + saut de ligne + `c`, la sortie vaut exactement `1. a\\n2. b\\nc\\n` ; un carnet vide produit une sortie vide et le code 0"
  2: "`carnet supprimer N`, pour 1 ≤ N ≤ nombre de notes, retire la N-ième note, affiche `Note N supprimée.` sur la sortie standard et renvoie le code 0 ; les autres notes gardent leur ordre et leur texte octet pour octet"
  3: "Avec trois notes, après `carnet supprimer 2`, `carnet lister` affiche `1.` suivi de l'ancienne note 1 et `2.` suivi de l'ancienne note 3 (numéro de position recalculé, décision Q12 option A)"
  4: "Un numéro entier hors de 1..N (`0`, N+1, ou tout numéro sur un carnet vide ou absent) renvoie le code 1 avec un message en français sur la sortie d'erreur qui cite le numéro ; le carnet reste identique octet pour octet et n'est pas créé s'il n'existait pas"
  5: "`carnet supprimer` sans argument, avec un argument non entier (`abc`, `1.5`) ou négatif (`-1`) renvoie le code 2 avec un message d'usage sur la sortie d'erreur, sans modifier le carnet"
  6: "Un carnet illisible ou au JSON invalide fait renvoyer le code 1 à `carnet supprimer`, fichier identique octet pour octet ; `supprimer` passe par la fonction sous verrou de la session 08 (un test tient le verrou et constate que `supprimer` attend)"
  7: "`carnet chercher` et `carnet exporter` gardent leur sortie de la v0.1.0 (textes sans numéro) ; les tests existants qui comparaient à la sortie de `lister` sont adaptés sans être supprimés ni désactivés : le nombre de fonctions `def test_` de chaque fichier de `tests/` est supérieur ou égal à celui de `main`"
  8: "`docs/GUIDE.md` montre la sortie numérotée dans ses exemples de `carnet lister` et contient une section `carnet supprimer` avec un exemple réussi et un exemple `# code de sortie : 1` ; `tests/test_guide.py` passe, son test de détection d'une commande non documentée utilisant un nom fictif autre que `supprimer`"
  9: "`pyproject.toml` porte la version `0.2.0`, `carnet --version` affiche `carnet 0.2.0` et `VERSION_ATTENDUE` de `tests/test_version.py` vaut `0.2.0`"
  10: "Un test pytest reproduit le retour 4 (numéro absent de `lister`, sous-commande `supprimer` inconnue) ; le rapport montre qu'il échoue sur le code de `9274fc8` et passe après le correctif"
  11: "Chaque critère de 1 à 6 est couvert par au moins un test pytest ; CI verte avec l'artefact `junit`"
  12: "Rapport `rapports/09-supprimer-note.md` poussé, rédigé d'après `rapports/MODELE.md`"
recette: sessions/09-supprimer-note.recette.md
---

# Session 09 — Numérotation de lister et suppression d'une note (retour 4)

## Objectif

Livrer le **retour 4** de `spec/retours-01.md` (amélioration demandée par le porteur, qui
prime sur la spécification) : « `carnet lister` affiche un numéro devant chaque note.
`carnet supprimer NUMÉRO` retire cette note. Un numéro inexistant affiche un message clair
en français et ne change rien. »

Décision du porteur (Q12, option A,
`decisions/2026-12-23-q12-retour-4-le-numero-affiche-par-carnet-lister-et-attendu.md`) :
le numéro est la **position dans l'ordre de saisie** (1 à N), recalculée après chaque
suppression, identique aux sections `## Note N` de l'export. Le format de stockage ne
change pas ; aucune migration.

## Périmètre

- `src/carnet/cli.py` :
  - `run_lister` écrit `f"{numero}. {texte}\n"` (hypothèse Q13) ; une note multiligne n'a
    le numéro que sur sa première ligne ;
  - nouvelle sous-commande `supprimer` avec un argument positionnel `numero` ; aide et
    messages en français ; `Note N supprimée.` en cas de succès (hypothèse Q14, pas de
    confirmation) ;
  - **attention** : `argparse` accepte `-1` comme argument positionnel (vérifié sous
    Python 3.12 : `type=int` renvoie `-1` sans erreur). Le critère 5 impose le code 2 pour
    un négatif : le type de l'argument (fonction de conversion qui lève
    `argparse.ArgumentTypeError`) refuse les entiers négatifs ; `0` est un entier valide
    pour l'analyseur et donne le code 1 (critère 4).
- `src/carnet/storage.py` : suppression par position au moyen de la fonction sous verrou
  livrée par la session 08 ; un numéro hors bornes lève une erreur dédiée (ou
  `StorageError`) **avant** toute écriture, de sorte que le fichier n'est ni réécrit ni
  créé.
- Tests :
  - `tests/test_supprimer.py` (nouveau) : critères 2 à 6 et 10 ;
  - `tests/test_ajouter_lister.py` : sortie numérotée (critère 1) ; les tests « octet
    pour octet » existants comparent désormais le texte après le préfixe `N. ` ;
  - `tests/test_chercher.py`, `test_chercher_meme_format_que_lister` : `chercher` garde
    la sortie sans numéro (hypothèse Q15) ; le test compare aux textes saisis et à la
    sortie de `lister` privée de ses préfixes ;
  - `tests/test_exporter.py`, `test_exporter_contient_toutes_les_notes_comme_lister` :
    même adaptation ;
  - `tests/test_guide.py`, `test_une_commande_non_documentee_est_detectee` : il ajoute
    aujourd'hui une sous-commande fictive `supprimer` ; une fois `supprimer` déclarée,
    `add_parser("supprimer")` lève `argparse.ArgumentError: conflicting subparser`
    (vérifié sous Python 3.12). Remplacer le nom fictif (par exemple `renommer`) sans
    affaiblir l'assertion ;
  - `tests/test_version.py` : `VERSION_ATTENDUE = "0.2.0"`.
- `docs/GUIDE.md` : sorties numérotées dans les exemples `carnet lister` (sections
  « Emplacement du fichier de notes » et `carnet lister`), nouvelle section
  `## \`carnet supprimer\` — supprimer une note` avec un exemple réussi et un numéro
  inexistant (`# code de sortie : 1`), ligne du tableau des codes de sortie complétée.
  Les exemples sont rejoués dans l'ordre par `tests/test_guide.py` : placer la suppression
  pour que les sorties de `chercher` et de l'export montrées ensuite restent justes (par
  exemple supprimer une note ajoutée exprès).
- `pyproject.toml` : `version = "0.2.0"` (hypothèse Q19 ; seule évolution fonctionnelle de
  la livraison 2). Le guide garde `carnet …` comme forme de la version.

## Hors périmètre

- Numéro dans la sortie de `carnet chercher` (hypothèse Q15, suite du plan).
- Identifiant stable, suppression de plusieurs notes, confirmation interactive,
  modification d'une note.
- `livraisons/01/guide-de-test.md` (document de la livraison 1, tenu par l'orchestrateur).
- Modification de `spec/` ou de la CI.

## Notes

- Contradiction relevée par la critique v2 : E2 (« relue à l'identique ») et le critère 1
  de la session 02 s'entendent désormais « identique après le préfixe `N. ` ». Le retour 4,
  d'origine porteur, prime.
- Reproduction attendue sur `9274fc8` : `carnet supprimer 1` y renvoie le code 2
  (`invalid choice`) et `lister` n'affiche aucun numéro.
