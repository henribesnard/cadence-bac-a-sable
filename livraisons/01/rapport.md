# Rapport de livraison 1 — v0.1.0

| Élément | Valeur |
| --- | --- |
| Commit livré | `9274fc86bbb75c6d83e6474462aab338b4f300ba` |
| Tag | v0.1.0 |
| Plan | version 1 |
| Spécification | version 1 (e171eca) |
| Sessions | 5 livrées, 2 abandonnées |
| Coût | 0.00 € |

## Vérification finale

Verdict : **validée avec réserves** (modèle mistral-large-4-0).

## Fonctionnalités livrées

### 01 — Socle du paquet carnet et commande --version (livrée)

- `python -m pip install -e ".[dev]"` réussit depuis un nouveau clone sous Python 3.12 et installe pytest
- `carnet --version` et `python -m carnet --version` affichent exactement `carnet 0.1.0` et renvoient le code 0
- La version `0.1.0` n'est écrite qu'une seule fois, dans `pyproject.toml`, et le code la lit par `importlib.metadata.version("carnet")`
- `carnet` sans sous-commande ou avec une sous-commande inconnue renvoie le code 2 ; `carnet --help` renvoie le code 0
- `src/carnet/cli.py` expose `build_parser()` qui renvoie l'analyseur `argparse` et `main(argv=None)` qui renvoie un code de sortie entier
- `python -m pytest --junitxml=rapports-junit/pytest.xml` passe avec au moins 3 tests ; CI verte avec l'artefact `junit`
- Rapport `rapports/01-socle.md` poussé, rédigé d'après `rapports/MODELE.md`

### 02 — Saisie et relecture des notes (ajouter, lister) (livrée)

- Après `carnet ajouter "texte"` (code 0), `carnet lister` affiche ce texte octet pour octet, y compris accents, espaces de début et de fin et sauts de ligne internes
- `carnet lister` affiche toutes les notes dans l'ordre de saisie, chacune suivie d'un saut de ligne ; un carnet vide produit une sortie vide et le code 0
- Le fichier est lu et écrit à l'emplacement donné par `CARNET_FICHIER`, sinon `$XDG_DATA_HOME/carnet/notes.json`, sinon `~/.local/share/carnet/notes.json` ; le dossier parent est créé s'il manque
- Le fichier de stockage est du JSON UTF-8 ; un fichier absent vaut carnet vide
- Un fichier illisible ou au JSON invalide fait renvoyer le code 1 avec un message en français sur la sortie d'erreur, et le fichier reste identique octet pour octet
- `carnet ajouter` sans argument renvoie le code 2 ; un texte vide ou fait seulement d'espaces est refusé avec le code 2 et aucune note n'est enregistrée
- Chaque critère de 1 à 6 est couvert par au moins un test pytest ; CI verte avec l'artefact `junit`
- Rapport `rapports/02-saisie-notes.md` poussé, rédigé d'après `rapports/MODELE.md`

### 03 — Recherche des notes (chercher) (livrée)

- `carnet chercher MOT` affiche exactement les notes qui contiennent `MOT` comme sous-chaîne, dans l'ordre de saisie, au même format que `carnet lister`
- La recherche ignore la casse par `str.casefold` : `carnet chercher CAFÉ` trouve la note « un café » ; elle ne normalise pas les accents : `carnet chercher cafe` ne la trouve pas
- Aucune note trouvée ou carnet vide : sortie standard vide et code 0
- `carnet chercher` sans terme ou avec un terme vide ou fait seulement d'espaces renvoie le code 2
- Un fichier de stockage illisible fait renvoyer le code 1 avec un message en français sur la sortie d'erreur
- Chaque critère de 1 à 5 est couvert par au moins un test pytest dont les notes sont créées avec `carnet ajouter` ; CI verte avec l'artefact `junit`
- Rapport `rapports/03-recherche-notes.md` poussé, rédigé d'après `rapports/MODELE.md`

### 04 — Export des notes en Markdown (exporter) (livrée)

- `carnet exporter CHEMIN` écrit en UTF-8 un fichier Markdown qui contient toutes les notes du carnet, renvoie le code 0 et affiche le chemin écrit
- Le fichier commence par la ligne `# Carnet de notes`, puis une section `## Note N` par note (N de 1 au nombre de notes) dans l'ordre de saisie, suivie du texte exact de la note
- Un carnet vide produit un fichier qui contient seulement le titre `# Carnet de notes`
- Un fichier existant à `CHEMIN` est écrasé ; `CHEMIN` manquant renvoie le code 2
- Un dossier parent inexistant ou un stockage illisible fait renvoyer le code 1 avec un message en français sur la sortie d'erreur, sans créer de fichier
- Chaque critère de 1 à 5 est couvert par au moins un test pytest ; CI verte avec l'artefact `junit`
- Rapport `rapports/04-export-notes.md` poussé, rédigé d'après `rapports/MODELE.md`

### 05 — Guide utilisateur du carnet (livrée)

- `docs/GUIDE.md`, en français, contient une section par sous-commande (`ajouter`, `lister`, `chercher`, `exporter`) et l'option `--version`, chacune avec au moins un bloc de code montrant `carnet <commande>`
- `tests/test_guide.py` lit les sous-commandes déclarées par `build_parser()` et échoue si l'une d'elles n'a pas de section et d'exemple `carnet <commande>` dans `docs/GUIDE.md`
- Le guide décrit l'installation (`python -m pip install -e .`), l'emplacement du fichier de notes et la variable `CARNET_FICHIER`, et les codes de sortie 0, 1 et 2
- Chaque exemple du guide, exécuté dans un répertoire temporaire avec `CARNET_FICHIER` défini, renvoie le code indiqué par le guide ; un test pytest le vérifie
- `README.md` présente le projet en une phrase et renvoie vers `docs/GUIDE.md` par un lien relatif
- CI verte avec l'artefact `junit` ; rapport `rapports/05-guide-utilisateur.md` poussé, rédigé d'après `rapports/MODELE.md`

### R1 — Réparation de la CI de main (abandonnée)

Aucun critère d'acceptation lisible dans le plan.

### R2 — Réparation de la CI de main (abandonnée)

Aucun critère d'acceptation lisible dans le plan.

## Déroulement et coûts

| Session | PR | Passes | Recettes refusées | Coût (€) |
| --- | --- | --- | --- | --- |
| 01 | #3 | 5 | 0 | 0.00 |
| 02 | #5 | 2 | 0 | 0.00 |
| 03 | #6 | 2 | 0 | 0.00 |
| 04 | #7 | 2 | 0 | 0.00 |
| 05 | #8 | 3 | 0 | 0.00 |
| R1 | #2 | 1 | 0 | 0.00 |
| R2 | #4 | 1 | 0 | 0.00 |

| Fournisseur | Coût (€) | Consommation |
| --- | --- | --- |
| anthropic | 0.00 | 9.5901 usd_cli |
| mistral | 0.00 | 2376386 jetons, 0 usd_cli |

## Réserves ouvertes

- Vérification finale : Export vers le fichier de stockage lui-même : perte silencieuse de toutes les notes
- Vérification finale : Ajouts simultanés : perte silencieuse de notes (pas de verrou)
- Vérification finale : Écriture de l'export non atomique : destination tronquée si l'écriture est interrompue

## Non vérifié

- 01 : Tests non exécutés localement : aucun interpréteur Python disponible ni téléchargeable dans l'environnement de la passe ; seule la CI les a exécutés
- 01 : Nombre de tests dans l'artefact junit (14 attendus) et absence de repli vers 'pip install -e .' dans l'étape Installation : journal et artefact non lisibles (stockage refusé par le proxy)
- 01 : Messages propres à argparse (usage, erreurs) restés en anglais, comportement par défaut retenu par la session
- 01 : Aucun interpréteur Python dans l'environnement de la passe : les tests n'ont pas été lancés localement, seulement par la CI
- 01 : Journal du job et contenu de l'artefact junit illisibles (le proxy renvoie 403) : nombre de tests comptés non observé, et la CI tolère le code 5 de pytest (aucun test collecté)
- 01 : Repli éventuel de l'étape Installation vers pip install -e . non observable dans le journal
- 01 : Écart de nommage : l'ordre de passe cite sessions/01-socle-du-paquet-carnet-et-commande-versi.md, absent du plan (fichier réel : sessions/01-socle.md) ; deux rapports coexistent, rapports/01-socle.md (critère 7) et rapports/01-socle-du-paquet-carnet-et-commande-versi.md (ordre de passe)
- 01 : Suite de tests, installation et commande carnet non relancées dans cette passe : aucun interpréteur Python dans l'environnement
- 01 : Nombre exact de tests dans l'artefact junit jamais observé directement
- 01 : Résultat de la CI sur le commit d9471ed non consulté (ni gh ni jeton d'API)
- 01 : Compte rendu non publié en commentaire de la PR #3 (ni gh ni jeton d'API)
- 01 : Contenu de l'artefact junit et journal de la CI non lisibles depuis l'environnement (domaine non joignable) : seule la conclusion success du check-run est observée
- 01 : Bornes setuptools 61.0.0 (pyproject.toml) et 64.0.0 (éditable PEP 660) relevées par une passe précédente, non revérifiées dans cette passe
- 01 : Borne minimale setuptools (>=64, PEP 660) non revérifiée dans la documentation officielle (domaine non joignable) ; setuptools 64.0.0 confirmé exister sur pypi.org et installation éditable fonctionnelle, mais la correspondance borne/fonctionnalité n'est pas vérifiée à la source documentaire.
- 01 : Contenu de l'artefact junit de la CI non téléchargeable (domaine non joignable) : seul le nom 'junit' et la conclusion success du check-run ont été observés via l'API GitHub.
- 02 : Contenu de l'artefact junit et journal du job de CI : domaine non joignable, seule la conclusion success du check-run est observée
- 02 : Les messages propres à argparse (usage:, arguments manquants) restent en anglais
- 02 : Un texte commençant par '-' exige '--' (carnet ajouter -- "-x") ; non documenté
- 02 : Fichier de notes écrit avec les droits 0600 (tempfile.mkstemp), non décidé par le porteur
- 02 : Une valeur relative de XDG_DATA_HOME est utilisée telle quelle
- 02 : Contenu de l'artefact junit de la CI (domaine des artefacts non joignable) : seule son existence via l'API GitHub a été vérifiée ; le nombre de tests (86) a été mesuré en local avec la même commande que la CI.
- 02 : Le fichier decisions/2026-12-22-aucun-modele-disponible-pour-la-passe-de-recette-de-la.md cité par l'ordre de passe n'existe pas sur la branche ; son contenu (option B, modèle de niveau inférieur) a été appliqué tel que transmis dans l'ordre et n'a pas d'effet sur la recette.
- 03 : Contenu de l'artefact junit et journal du job de CI : domaine non joignable, seule la conclusion du check-run (success) a été lue
- 03 : Message d'argparse en anglais pour carnet chercher sans terme (comportement par défaut, déjà retenu aux sessions 01 et 02)
- 03 : Terme commençant par un tiret (carnet chercher -x) : exige --, ni testé ni documenté
- 03 : Contenu XML de l'artefact junit et journal du job de CI : domaine non joignable depuis la passe ; seule l'existence/le nom de l'artefact `junit` et la conclusion `success` du check-run ont été vérifiées par l'API GitHub. Nombre de tests 119 vs 86 mesuré en local par collecte pytest.
- 03 : Message d'argparse en anglais pour `carnet chercher` sans terme (code 2 conforme ; comportement déjà retenu aux sessions 01/02). Terme commençant par un tiret exige `--` (hors critères).
- 04 : Présence et contenu de l'artefact junit de la CI : journaux et artefacts non joignables, seule la conclusion success du check-run est lue
- 04 : Écriture non atomique : comportement en cas d'erreur pendant l'écriture même (disque plein) non testé, fichier partiel possible
- 04 : Fins de ligne \n sans conversion : seul Linux a été essayé
- 04 : CHEMIN commençant par un tiret (nécessite --) ou contenant des octets non UTF-8 : non testé
- 04 : Message d'argparse sans chemin en anglais (comportement par défaut)
- 04 : Le contenu du pytest.xml de l'artefact junit de la CI n'est pas téléchargeable (domaine non joignable) ; seule la présence de l'artefact et la conclusion verte du check-run ont été vérifiées via l'API GitHub. Le nombre de tests (149) a été re-vérifié en local avec la même commande que la CI.
- 05 : CI verte et présence de l'artefact junit pour les commits de la passe : aucune PR ouverte, donc aucun check-run
- 05 : Lecture des sous-commandes par les attributs internes d'argparse (parser._actions, argparse._SubParsersAction), non publics
- 05 : Messages d'usage d'argparse cités en anglais d'après Python 3.12.16 ; une autre version de Python peut les formuler autrement
- 05 : Présence de l'artefact junit : domaine des artefacts non joignable, seul l'état vert du check-run tests a été lu
- 05 : La lecture des sous-commandes repose sur parser._actions et argparse._SubParsersAction, des noms internes d'argparse
- 05 : Les messages d'usage d'argparse cités par le guide sont ceux de Python 3.12 en anglais
- 05 : Contenu du pytest.xml de l'artefact junit de la CI non téléchargé (domaine des artefacts non joignable) : seule la présence de l'artefact junit (nom, taille via métadonnées API) et la conclusion verte du check-run tests ont été lues ; le nombre de tests (167) a été vérifié en local avec la même commande que la CI.
- 05 : Les deux décisions citées par l'ordre de passe existent sur main (commits 800f968 et 2400da2) mais pas sur la branche de session ; lues depuis main.
- R1 : Journal texte des jobs non lu (lecture authentifiée de l'API indisponible pour cette passe) ; seuls les états des étapes ont été lus, tous en success.
- R1 : Hypothèse : le signal « CI rouge » viendrait de l'état combiné pending de /commits/5daf469/status (0 statut posé) ou d'une suite à 0 test (pytest code 5, accepté par la CI).
- R1 : Python absent de l'environnement de la passe : aucune exécution locale de pytest (le dépôt ne contient aucun test).
- R2 : Journal texte des jobs de la CI non lu (il faut un accès authentifié au journal) ; seuls les états des étapes ont été lus via l'API.
- R2 : Cause du faux déclenchement de RG-12 non vérifiée : hypothèse d'un statut combiné pending à 0 statut (/commits/1283f21/status) ou de 0 test dans l'artefact junit (pytest code 5, accepté par la CI).
- R2 : Aucune exécution locale de pytest : Python est absent de l'environnement de la passe, et main ne contient aucun test.
- Vérification finale : Le contenu XML de l'artefact `junit` de la CI n'a pas pu être téléchargé (l'hôte de téléchargement des artefacts GitHub n'est pas joignable depuis ce conteneur) ; sa présence, son nom exact et sa taille (2536 octets, non expiré) ont été vérifiés par l'API GitHub, et la suite a été rejouée localement avec les mêmes commandes que la CI (167 tests, 0 échec, JUnit local généré).
