# Guide de test — livraison 1 (v0.1.0)

Version à essayer : tag `v0.1.0`, commit `9274fc8`.

## T1 — Installer le carnet depuis un clone du dépôt

Sessions : 01

**Avant de commencer.** Cloner le dépôt, se placer à la racine du clone, disposer de Python 3.12 ou plus récent. Créer un environnement virtuel pour ne rien installer dans le Python du système.

**À faire**

1. Créer un venv Python 3.12 et l'activer
2. Installer le paquet en mode éditable avec l'extra dev (installe aussi pytest)
3. Vérifier que la commande `carnet` répond et affiche la version

```sh
python3.12 -m venv /tmp/venv-carnet && . /tmp/venv-carnet/bin/activate
cd <racine-du-clone> && python -m pip install -e ".[dev]"
carnet --version
python -m carnet --version
```

**À constater**

`carnet --version` et `python -m carnet --version` affichent exactement `carnet 0.1.0` et renvoient le code 0 (constaté).

## T2 — Aide et usage incorrect

Sessions : 01

**Avant de commencer.** Avoir installé le carnet (point 1).

**À faire**

1. Lancer `carnet --help`
2. Lancer `carnet` sans sous-commande, puis avec une sous-commandande inconnue, et noter le code de sortie

```sh
carnet --help
carnet; echo "code=$?"
carnet inconnue; echo "code=$?"
```

**À constater**

`--help` affiche l'aide en français et renvoie code 0 ; sans commande ou avec une commande inconnue, un usage est écrit sur la sortie d'erreur et le code est 2 (constaté).

## T3 — Ajouter des notes et les relire à l'identique

Sessions : 02

**Avant de commencer.** Dossier d'essai vide ; `export CARNET_FICHIER=$PWD/notes.json` pour ne jamais toucher au vrai carnet.

**À faire**

1. Ajouter une note avec accents, espaces de début/fin et saut de ligne interne
2. Ajouter deux autres notes
3. Lister le carnet et comparer octet pour octet
4. Essayer un texte vide ou fait seulement d'espaces

```sh
export CARNET_FICHIER=$PWD/notes.json
carnet ajouter "  Café — 1er essai
ligne 2  "
carnet ajouter premiere
carnet ajouter deuxieme
carnet lister | od -c | head
carnet lister > sortie.txt && printf '  Café — 1er essai\nligne 2  \npremiere\ndeuxieme\n' > attendu.txt && cmp sortie.txt attendu.txt && echo identique
carnet ajouter "   "; echo "code=$?"
```

**À constater**

Chaque ajout affiche « Note ajoutée. » et code 0 ; `lister` affiche les trois notes dans l'ordre de saisie, la première identique octet pour octet (`cmp` : identique) ; `ajouter "   "` renvoie code 2 et n'enregistre rien (constaté).

## T4 — Choisir l'emplacement du fichier de notes et constater le carnet vide

Sessions : 02

**Avant de commencer.** Dossier d'essai ; le vrai carnet n'est jamais utilisé car CARNET_FICHIER est fixé.

**À faire**

1. Lister un carnet inexistant
2. Ajouter via XDG_DATA_HOME sans CARNET_FICHIER
3. Ajouter via HOME seul sans les deux variables
4. Vérifier que le dossier parent est créé

```sh
CARNET_FICHIER=$PWD/vide.json carnet lister; echo "code=$?"
env -u CARNET_FICHIER XDG_DATA_HOME=$PWD/xdg carnet ajouter test-xdg && ls $PWD/xdg/carnet/notes.json
env -u CARNET_FICHIER -u XDG_DATA_HOME HOME=$PWD/home carnet ajouter test-home && ls $PWD/home/.local/share/carnet/notes.json
CARNET_FICHIER=$PWD/nouveau/dossier/notes.json carnet ajouter x && ls $PWD/nouveau/dossier/notes.json
```

**À constater**

Carnet vide : aucune sortie, code 0, fichier non créé ; les trois emplacements sont bien écrits, avec leurs dossiers parents (constaté).

## T5 — Protéger le carnet contre un fichier illisible ou corrompu

Sessions : 02

**Avant de commencer.** Dossier d'essai avec CARNET_FICHIER fixé.

**À faire**

1. Écrire du contenu invalide dans le fichier de notes
2. Lister puis ajouter : noter code et message
3. Vérifier que le fichier n'a pas bougé

```sh
printf 'pas du json' > $CARNET_FICHIER && cp $CARNET_FICHIER avant
carnet lister; echo "code=$?"
carnet ajouter nouvelle; echo "code=$?"
cmp $CARNET_FICHIER avant && echo inchange
```

**À constater**

Code 1 avec un message en français sur la sortie d'erreur (« n'est pas un JSON valide ») pour les deux commandes, et le fichier inchangé octet pour octet (`inchange`) — constaté.

## T6 — Chercher des notes (casse ignorée, accents conservés)

Sessions : 03

**Avant de commencer.** Dossier d'essai ; export CARNET_FICHIER=$PWD/notes.json ; trois notes de départ.

**À faire**

1. Ajouter trois notes contenant « café » à des endroits différents
2. Chercher en minuscules, en majuscules avec accent, et sans accent
3. Chercher un terme absent

```sh
export CARNET_FICHIER=$PWD/notes.json
carnet ajouter "un café le matin"; carnet ajouter "réunion budget"; carnet ajouter "Café avec Léa"
carnet chercher caf; echo "code=$?"
carnet chercher CAFÉ; echo "code=$?"
carnet chercher cafe; echo "code=$?"
carnet chercher introuvable; echo "code=$?"
carnet chercher "  "; echo "code=$?"
```

**À constater**

`caf` et `CAFÉ` affichent « un café le matin » puis « Café avec Léa » (ordre de saisie, code 0) ; `cafe` n'affiche rien (code 0) ; terme absent : rien, code 0 ; terme blanc : code 2 — constaté.

## T7 — Exporter le carnet en Markdown

Sessions : 04

**Avant de commencer.** Dossier d'essai avec CARNET_FICHIER fixé et deux notes ajoutées.

**À faire**

1. Exporter vers un nouveau fichier et lire le résultat
2. Exporter vers un carnet vide
3. Écraser un fichier existant
4. Exporter vers un dossier inexistant

```sh
export CARNET_FICHIER=$PWD/notes.json; carnet ajouter "Première note"; carnet ajouter "$(printf 'Deuxième\nsur deux lignes')"
carnet exporter $PWD/export.md; echo "code=$?"; cat $PWD/export.md
CARNET_FICHIER=$PWD/vide.json carnet exporter $PWD/vide.md && cat $PWD/vide.md
echo ancien > $PWD/export.md && carnet exporter $PWD/export.md >/dev/null && head -1 $PWD/export.md
carnet exporter $PWD/absent/x.md; echo "code=$?"
```

**À constater**

Code 0 avec « Notes exportées dans … » ; export.md commence par `# Carnet de notes` puis `## Note 1` / `## Note 2` avec les textes exacts ; carnet vide = seul le titre ; écrasement effectif ; dossier absent = code 1, message français, dossier non créé — constaté.

## T8 — Lire le guide et les codes de sortie

Sessions : 05

**Avant de commencer.** Racine du clone du dépôt.

**À faire**

1. Ouvrir docs/GUIDE.md : une section par commande avec un exemple copiable
2. Vérifier le README
3. Rejouer les exemples d'erreurs du guide dans un dossier d'essai

```sh
cat docs/GUIDE.md
grep -n "docs/GUIDE.md" README.md
cd $PWD && carnet; echo "code=$?"
carnet ajouter ""; echo "code=$?"
carnet exporter archives/notes.md; echo "code=$?"
```

**À constater**

Le guide décrit l'installation (`python -m pip install -e .`), l'emplacement du fichier de notes (CARNET_FICHIER, XDG_DATA_HOME, ~/.local/share/carnet/notes.json) et les codes 0/1/2 ; README renvoie vers docs/GUIDE.md par un lien relatif ; les exemples d'erreurs renvoient bien les codes 2, 2 et 1 annoncés — constaté.
