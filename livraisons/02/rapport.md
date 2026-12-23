# Rapport de livraison 2 — v0.2.0

| Élément | Valeur |
| --- | --- |
| Commit livré | `fe60f44e8fae957baa7ba5597359d6ec2b1bbe63` |
| Tag | v0.2.0 |
| Plan | version 2 |
| Spécification | version 2 (6a03a43) |
| Sessions | 9 livrées, 2 abandonnées |
| Coût | 0.00 € |

## Vérification finale

Verdict : **validée** (modèle mistral-large-4-0).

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

### 06 — Refus d'un export vers le fichier du carnet (retour 1) (livrée)

- `carnet exporter CHEMIN` renvoie le code 1 avec un message en français sur la sortie d'erreur, et le carnet reste identique octet pour octet, quand `CHEMIN` désigne le carnet : même chemin textuel, chemin relatif ou avec `..`, lien symbolique vers le carnet, ou lien physique vers le carnet (`os.path.samefile`)
- Quand le carnet n'existe pas encore, `carnet exporter` vers son chemin renvoie le code 1 et ne crée aucun fichier à cet emplacement
- Après les étapes du retour 1 (deux `carnet ajouter`, puis `carnet exporter` vers `CARNET_FICHIER`), `carnet lister` renvoie le code 0 et affiche les deux notes
- Un export vers tout autre chemin garde le comportement de la session 04 (code 0, fichier existant écrasé) ; aucun test existant de `tests/test_exporter.py` n'est supprimé, désactivé ou marqué `skip`
- Un test pytest rejoue les étapes du retour 1 ; le rapport montre qu'il échoue sur le code de `9274fc8` et passe après le correctif (commande et sortie)
- La section `carnet exporter` de `docs/GUIDE.md` décrit le refus avec un exemple suivi de `# code de sortie : 1`, rejoué avec succès par `tests/test_guide.py`
- Chaque critère de 1 à 4 est couvert par au moins un test pytest ; CI verte avec l'artefact `junit`
- Rapport `rapports/06-export-refus-carnet.md` poussé, rédigé d'après `rapports/MODELE.md`

### 07 — Écriture atomique de l'export (retour 3) (livrée)

- Quand l'écriture de l'export échoue en cours de route (écriture simulée en échec, ou limite `resource.setrlimit(resource.RLIMIT_FSIZE, ...)` dans un sous-processus), `carnet exporter` renvoie le code 1 avec un message en français sur la sortie d'erreur et la destination existante garde son ancien contenu octet pour octet
- Après un tel échec, le dossier de la destination contient exactement les mêmes noms qu'avant (`os.listdir` comparé) : aucun fichier temporaire ni fichier partiel ne reste, et une destination absente n'est pas créée
- Un export réussi produit un fichier identique à `render_markdown` des notes, avec les droits d'une création ordinaire : `0o644` sous `umask 022` et `0o600` sous `umask 077`
- Une destination qui est un lien symbolique vers un fichier ordinaire reste un lien symbolique (`os.path.islink` renvoie vrai) et sa cible contient l'export
- Une destination existante qui n'est pas un fichier ordinaire (dossier, tube nommé créé par `os.mkfifo`) est refusée avec le code 1 et un message en français, sans blocage (le test termine en moins de 10 secondes) et sans rien modifier
- Les critères 1 à 5 de la session 04 et 1 à 4 de la session 06 restent vrais ; aucun test existant n'est supprimé, désactivé ou marqué `skip`
- Un test pytest reproduit le retour 3 (destination pré-remplie, écriture interrompue) ; le rapport montre qu'il échoue sur le code de `9274fc8` et passe après le correctif
- La section `carnet exporter` de `docs/GUIDE.md` dit qu'un fichier existant est remplacé entièrement ou laissé intact en cas d'erreur ; `tests/test_guide.py` passe
- Chaque critère de 1 à 5 est couvert par au moins un test pytest ; CI verte avec l'artefact `junit`
- Rapport `rapports/07-export-atomique.md` poussé, rédigé d'après `rapports/MODELE.md`

### 08 — Verrou du carnet pour les ajouts simultanés (retour 2) (livrée)

- 30 commandes `carnet ajouter "note $i"` lancées en parallèle en sous-processus renvoient toutes le code 0 et le carnet contient ensuite exactement 30 notes, chaque texte une seule fois ; le test répète ce scénario 4 fois et réussit les 4
- Test déterministe : pendant que le test tient un verrou exclusif `fcntl.flock` sur `.notes.json.lock`, un `carnet ajouter` lancé en sous-processus est encore en cours après 1 seconde ; une fois le verrou relâché, il renvoie le code 0 et sa note est enregistrée
- Si le verrou reste tenu au-delà du délai d'attente (10 secondes par défaut, constante de `carnet.storage`), `carnet ajouter` renvoie le code 1 avec un message en français sur la sortie d'erreur et le carnet reste identique octet pour octet
- Le fichier de verrou est `.<nom du carnet>.lock` dans le dossier du carnet, créé au besoin et jamais supprimé ; le format JSON du carnet est inchangé et les tests de `tests/test_storage.py` existants passent sans être supprimés ni désactivés
- `carnet lister`, `carnet chercher` et `carnet exporter` renvoient le code 0 pendant que le test tient le verrou (les lectures ne le prennent pas)
- Si le fichier de verrou ne peut pas être créé ou ouvert, `carnet ajouter` renvoie le code 1 avec un message en français et n'écrit aucune note
- La lecture-modification-écriture sous verrou est une fonction publique de `carnet.storage`, avec une docstring, que `add_note` utilise et que la session 09 réutilisera
- Un test pytest reproduit le retour 2 ; le rapport montre qu'il échoue sur le code de `9274fc8` et passe après le correctif (le test déterministe du critère 2 échoue de façon certaine sur `9274fc8`)
- Chaque critère de 1 à 7 est couvert par au moins un test pytest ; CI verte avec l'artefact `junit`
- Rapport `rapports/08-verrou-ajouts.md` poussé, rédigé d'après `rapports/MODELE.md`

### 09 — Numérotation de lister et suppression d'une note (retour 4) (livrée)

- `carnet lister` écrit chaque note sous la forme `N. texte` (numéro de position à partir de 1, point, espace, texte exact) dans l'ordre de saisie ; pour les notes `a` puis `b` + saut de ligne + `c`, la sortie vaut exactement `1. a\n2. b\nc\n` ; un carnet vide produit une sortie vide et le code 0
- `carnet supprimer N`, pour 1 ≤ N ≤ nombre de notes, retire la N-ième note, affiche `Note N supprimée.` sur la sortie standard et renvoie le code 0 ; les autres notes gardent leur ordre et leur texte octet pour octet
- Avec trois notes, après `carnet supprimer 2`, `carnet lister` affiche `1.` suivi de l'ancienne note 1 et `2.` suivi de l'ancienne note 3 (numéro de position recalculé, décision Q12 option A)
- Un numéro entier hors de 1..N (`0`, N+1, ou tout numéro sur un carnet vide ou absent) renvoie le code 1 avec un message en français sur la sortie d'erreur qui cite le numéro ; le carnet reste identique octet pour octet et n'est pas créé s'il n'existait pas
- `carnet supprimer` sans argument, avec un argument non entier (`abc`, `1.5`) ou négatif (`-1`) renvoie le code 2 avec un message d'usage sur la sortie d'erreur, sans modifier le carnet
- Un carnet illisible ou au JSON invalide fait renvoyer le code 1 à `carnet supprimer`, fichier identique octet pour octet ; `supprimer` passe par la fonction sous verrou de la session 08 (un test tient le verrou et constate que `supprimer` attend)
- `carnet chercher` et `carnet exporter` gardent leur sortie de la v0.1.0 (textes sans numéro) ; les tests existants qui comparaient à la sortie de `lister` sont adaptés sans être supprimés ni désactivés : le nombre de fonctions `def test_` de chaque fichier de `tests/` est supérieur ou égal à celui de `main`
- `docs/GUIDE.md` montre la sortie numérotée dans ses exemples de `carnet lister` et contient une section `carnet supprimer` avec un exemple réussi et un exemple `# code de sortie : 1` ; `tests/test_guide.py` passe, son test de détection d'une commande non documentée utilisant un nom fictif autre que `supprimer`
- `pyproject.toml` porte la version `0.2.0`, `carnet --version` affiche `carnet 0.2.0` et `VERSION_ATTENDUE` de `tests/test_version.py` vaut `0.2.0`
- Un test pytest reproduit le retour 4 (numéro absent de `lister`, sous-commande `supprimer` inconnue) ; le rapport montre qu'il échoue sur le code de `9274fc8` et passe après le correctif
- Chaque critère de 1 à 6 est couvert par au moins un test pytest ; CI verte avec l'artefact `junit`
- Rapport `rapports/09-supprimer-note.md` poussé, rédigé d'après `rapports/MODELE.md`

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
| 06 | #10 | 2 | 0 | 0.00 |
| 07 | #11 | 2 | 0 | 0.00 |
| 08 | #12 | 3 | 0 | 0.00 |
| 09 | #13 | 4 | 0 | 0.00 |
| R1 | #2 | 1 | 0 | 0.00 |
| R2 | #4 | 1 | 0 | 0.00 |

| Fournisseur | Coût (€) | Consommation |
| --- | --- | --- |
| anthropic | 0.00 | 19.6928 usd_cli |
| mistral | 0.00 | 9363199 jetons, 0 usd_cli |

## Réserves ouvertes

- 06 : Fenêtre non atomique entre le contrôle du refus et l'écriture : une course peut écraser le carnet (risque N1 confirmé)
- 07 : Export refusé vers un fichier inscriptible dans un dossier non inscriptible (N2 confirmé)
- 07 : Fichier temporaire caché restant après SIGKILL en pleine écriture
- 08 : N3 confirmé : la partie système (strerror) du message d'erreur suit la langue du système et non le français
- 09 : N2 confirmé : suppression sans confirmation, perte irréversible d'une note sur faute de frappe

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
- 06 : Comportement sur un système de fichiers insensible à la casse (macOS, Windows) quand le carnet n'existe pas encore et que CHEMIN ne diffère que par la casse : non vérifié (conteneur Linux seulement).
- 06 : Comportement sous Windows (liens symboliques, os.link) : non vérifié ; les tests sont exécutés sous Linux.
- 06 : N2 : os.path.samefile à travers un montage lié (bind mount) avec carnet absent — mount --bind refusé dans le conteneur (pas superutilisateur)
- 06 : N4 : système de fichiers insensible à la casse (macOS/Windows), carnet absent et CHEMIN ne différant que par la casse — conteneur Linux seul (sur Linux, Notes.json et notes.json sont deux fichiers distincts, export autorisé)
- 06 : N5 : comportement sous Windows (liens symboliques, os.link) — non testable ici
- 06 : Journaux/artefacts CI sur le domaine Actions non joignables ; statut lu par l'API GitHub (check-runs, artifacts)
- 07 : Comportement sous Windows (O_BINARY, os.replace sur un fichier ouvert par un autre processus) : non testé, la CI et le conteneur sont sous Linux.
- 07 : N3 : durabilité du renommage sans fsync du dossier (pas de coupure de courant possible ici) ; confirmé par lecture du code : fsync uniquement sur le descripteur du temporaire
- 07 : N6 : comportement sous Windows (O_BINARY, os.replace sur fichier ouvert ailleurs) non testé, conteneur et CI sous Linux
- 07 : Journaux de jobs CI et contenu de l'artefact junit non téléchargeables (domaine non joignable) ; statut lu via l'API GitHub (check-runs + liste des artefacts)
- 07 : Le fichier de décision cité dans l'ordre de passe existe sur main (f1c65c4) mais pas sur la branche de session ; il concerne le choix du modèle de recette, sans impact sur les vérifications
- 08 : Le comportement de fcntl.flock sur macOS et sur les autres systèmes POSIX que Linux n'a pas été essayé ; les tests ont tourné sous Linux seulement.
- 08 : Le contenu de l'artefact junit de la CI : les artefacts ne sont pas joignables depuis le conteneur ; seul l'état du check-run (success) a été lu.
- 08 : N2 : flock sur système de fichiers réseau et fcntl sous Windows non testables depuis ce conteneur Linux à disque local (hors périmètre déclaré).
- 08 : N4 : comportement de fcntl.flock sur macOS et autres POSIX non testable ici ; tous les essais ont tourné sous Linux.
- 08 : N5 : contenu de l'artefact junit de la CI non joignable depuis le conteneur ; seul l'état du check-run (success) a été lu par l'API GitHub.
- 09 : L'ancre #carnet-supprimer--supprimer-une-note du lien interne du guide suit la règle des ancres de GitHub ; son rendu sur GitHub n'a pas été vérifié.
- 09 : Journaux et artefact junit de la CI non consultables depuis le conteneur ; seul l'état des check-runs est lu par l'API (échec attribué à tests/test_verrou.py:228 d'après l'exécution locale).
- 09 : Hypothèses du plan appliquées telles quelles : Q13 (format N. texte), Q14 (pas de confirmation), Q15 (chercher sans numéro), Q19 (0.2.0).
- 09 : Journaux et artefact junit de la CI non consultables depuis le conteneur ; seul l'état des check-runs est lu par l'API.
- 09 : N5 : contenu de l'artefact junit et journaux des jobs de CI non joignables depuis le conteneur ; seul le check-run 'tests' (completed/success sur e2ac3cd et 4c454cd) a été lu par l'API GitHub ; la présence de l'artefact est garantie par .github/workflows/ci.yml (upload-artifact name=junit, if-no-files-found: error)
- 09 : N3 : rendu HTML réel sur GitHub de l'ancre #carnet-supprimer--supprimer-une-note non vérifiable (github.com non joignable depuis le conteneur) ; ancre vérifiée conforme à l'algorithme documenté de github-slugger par calcul local
- R1 : Journal texte des jobs non lu (lecture authentifiée de l'API indisponible pour cette passe) ; seuls les états des étapes ont été lus, tous en success.
- R1 : Hypothèse : le signal « CI rouge » viendrait de l'état combiné pending de /commits/5daf469/status (0 statut posé) ou d'une suite à 0 test (pytest code 5, accepté par la CI).
- R1 : Python absent de l'environnement de la passe : aucune exécution locale de pytest (le dépôt ne contient aucun test).
- R2 : Journal texte des jobs de la CI non lu (il faut un accès authentifié au journal) ; seuls les états des étapes ont été lus via l'API.
- R2 : Cause du faux déclenchement de RG-12 non vérifiée : hypothèse d'un statut combiné pending à 0 statut (/commits/1283f21/status) ou de 0 test dans l'artefact junit (pytest code 5, accepté par la CI).
- R2 : Aucune exécution locale de pytest : Python est absent de l'environnement de la passe, et main ne contient aucun test.
- Vérification finale : Exécution réelle de la CI GitHub Actions sur fe60f44 (workflow vert + artefact « junit » publié) : non vérifiable depuis ce bac à sable (réseau limité à pypi.org/files.pythonhosted.org, pas d'accès à github.com). Vérifié à la source et localement : .github/workflows/ci.yml lance « python -m pytest --junitxml=rapports-junit/pytest.xml » puis publie l'artefact nommé « junit » (if-no-files-found: error) ; la même commande localement produit rapports-junit/pytest.xml avec 278 tests, tous au vert.
- Vérification finale : La suite de tests suppose la commande « carnet » résoluble via le PATH (shutil.which) : hors PATH (venv non activé), 81 tests de sous-processus échouent. C'est le comportement attendu d'une installation pip classique (comme en CI où le dossier des scripts est dans le PATH) ; constaté à l'installation et contourné en activant le venv.
