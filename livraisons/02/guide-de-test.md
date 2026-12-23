# Guide de test — livraison 2 (v0.2.0)

Version à essayer : tag `v0.2.0`, commit `fe60f44`.

## T1 — Installer le carnet depuis un clone du dépôt

Sessions : 01

**Avant de commencer.** Ouvrir un terminal, cloner le dépôt, se placer à sa racine. Créer un environnement virtuel Python 3.12 pour ne pas toucher au Python du système.

**À faire**

1. Créer le venv
2. Installer le paquet avec ses extras de développement (pytest)
3. Vérifier la commande et la version

```sh
python -m venv venv
venv/bin/python -m pip install -e ".[dev]"
venv/bin/carnet --version
```

**À constater**

L'installation affiche « Successfully installed carnet-0.2.0 … pytest-9.2.0 ». « carnet --version » affiche « carnet 0.2.0 » et renvoie le code 0. Activer le venv (export PATH="$PWD/venv/bin:$PATH") met aussi la commande « carnet » dans le PATH.

## T2 — Choisir où vivent les notes avec CARNET_FICHIER

Sessions : 02

**Avant de commencer.** Créer un dossier d'essai vide pour ne jamais toucher aux vraies notes.

**À faire**

1. Définir CARNET_FICHIER vers un chemin dans le dossier d'essai
2. Ajouter une note
3. Relire

```sh
mkdir -p /tmp/essai-carnet && cd /tmp/essai-carnet
export CARNET_FICHIER=/tmp/essai-carnet/notes.json
carnet ajouter "Première note"
carnet lister
```

**À constater**

« Note ajoutée. » (code 0) puis « 1. Première note » (code 0). Le fichier /tmp/essai-carnet/notes.json existe, en JSON UTF-8. Sans CARNET_FICHIER, le fichier va dans $XDG_DATA_HOME/carnet/notes.json puis ~/.local/share/carnet/notes.json, créé avec ses dossiers.

## T3 — Ajouter et relire des notes, texte exact

Sessions : 02, 09

**Avant de commencer.** Dossier d'essai avec CARNET_FICHIER défini.

**À faire**

1. Ajouter plusieurs notes, dont une avec accents et sauts de ligne
2. Lister
3. Vérifier les refus

```sh
carnet ajouter "  espaces conservés  "
carnet ajouter "$(printf 'ligne1\nligne2')"
carnet lister
carnet ajouter "" ; echo $?
carnet ajouter "   " ; echo $?
carnet ajouter ; echo $?
```

**À constater**

lister affiche « 1.   espaces conservés  " puis « 2. ligne1 » et « ligne2 » (numéro sur la première ligne seulement), octets exacts. Texte vide, espaces seuls ou argument manquant : code 2, aucune note enregistrée.

## T4 — Chercher des notes

Sessions : 03

**Avant de commencer.** Carnet contenant « un café au lait », « PAIN brioché », « thé vert ».

**À faire**

1. Chercher avec casse différente, sans accent, sans résultat, terme invalide

```sh
carnet chercher CAFÉ
carnet chercher cafe ; echo $?
carnet chercher pain
carnet chercher xyz ; echo $?
carnet chercher "   " ; echo $?
```

**À constater**

CAFÉ trouve « un café au lait » ; cafe ne trouve rien (code 0, sortie vide) ; pain trouve « PAIN brioché » ; xyz : sortie vide code 0 ; terme vide/espaces : code 2.

## T5 — Exporter le carnet en Markdown

Sessions : 04

**Avant de commencer.** Carnet avec 3 notes, dossier d'essai courant.

**À faire**

1. Exporter
2. Lire le fichier produit
3. Tester carnet vide, écrasement, erreurs

```sh
carnet exporter notes.md ; echo $?
cat notes.md
CARNET_FICHIER=/tmp/essai-carnet/vide.json carnet exporter vide.md && cat vide.md
echo ANCIEN > notes.md && carnet exporter notes.md && head -1 notes.md
carnet exporter sans/dossier/notes.md ; echo $?
carnet exporter ; echo $?
```

**À constater**

Code 0 + « Notes exportées dans notes.md. » ; le fichier commence par « # Carnet de notes » puis « ## Note 1 »… avec les textes exacts. Carnet vide : fichier = « # Carnet de notes » seul. Fichier existant écrasé. Dossier parent inexistant : code 1, rien créé. Argument manquant : code 2.

## T6 — Protéger le carnet contre un export sur lui-même

Sessions : 06

**Avant de commencer.** Carnet avec 2 notes ; noter son md5.

**À faire**

1. Tenter l'export vers le carnet de 5 façons, puis relire

```sh
md5sum notes.json
carnet exporter "$CARNET_FICHIER" ; echo $?
carnet exporter notes.json ; echo $?
carnet exporter sous/../notes.json ; echo $?
ln -s notes.json lien.json && carnet exporter lien.json ; echo $?
ln notes.json dur.json && carnet exporter dur.json ; echo $?
md5sum notes.json && carnet lister ; echo $?
CARNET_FICHIER=/tmp/essai-carnet/absent.json carnet exporter /tmp/essai-carnet/absent.json ; echo $?; ls /tmp/essai-carnet/absent.json
```

**À constater**

Chaque tentative : code 1 + « … est le fichier du carnet ; export refusé… » sur stderr. md5 inchangé, les 2 notes toujours listées (code 0).Lien symbolique conservé. Carnet absent : code 1 et aucun fichier créé.

## T7 — Exporter sans jamais laisser de fichier partiel

Sessions : 07

**Avant de commencer.** Carnet de 150 notes ; destination pré-remplie.

**À faire**

1. Interrompre l'écriture par une limite de taille, vérifier la destination
2. Vérifier droits et lien symbolique

```sh
echo "ANCIEN CONTENU IMPORTANT" > export.md && md5sum export.md
( ulimit -f 4 ; carnet exporter export.md ) ; echo $?
md5sum export.md ; cat export.md
ls -a | grep -c '\.tmp$'
( ulimit -f 4 ; carnet exporter absent.md ) ; echo $?; ls absent.md
( umask 022 ; carnet exporter e1.md ) && stat -c %a e1.md
( umask 077 ; carnet exporter e2.md ) && stat -c %a e2.md
echo old > cible.md && ln -s cible.md lien.md && carnet exporter lien.md && [ -L lien.md ] && echo lien conservé && head -1 cible.md
```

**À constater**

Écriture interrompue : code 1 + « File too large », md5 de export.md inchangé (« ANCIEN CONTENU IMPORTANT » conservé), 0 fichier .tmp, absent.md non créé. Droits : 644 sous umask 022, 600 sous umask 077. Lien symbolique conservé, sa cible contient l'export.

## T8 — Lancer plusieurs ajouts en même temps sans perdre de notes

Sessions : 08

**Avant de commencer.** Dossier d'essai, CARNET_FICHIER défini, carnet frais.

**À faire**

1. Lancer 30 ajouts en parallèle, attendre, compter
2. Répéter 4 fois

```sh
for i in $(seq 1 30); do carnet ajouter "note $i" & done; wait
carnet lister | grep -c '^[0-9]'
python3 -c "import json; d=json.load(open('notes.json')); print(len(d), len(set(n['texte'] for n in d)))"
ls -a | grep lock
```

**À constater**

30 notes, 30 textes uniques, à chaque essai (répété 4 fois). Le fichier .notes.json.lock existe à côté du carnet et n'est jamais supprimé. lister/chercher/exporter répondent code 0 même pendant qu'un autre processus tient le verrou ; au-delà de 10 s d'attente, ajouter renvoie code 1 et le carnet est inchangé.

## T9 — Supprimer une note par son numéro

Sessions : 09

**Avant de commencer.** Carnet avec « a », « b\nc », « trois ».

**À faire**

1. Lister, supprimer la 2e, relire, tester les numéros invalides

```sh
carnet lister | od -c
carnet supprimer 2 ; echo $?
carnet lister
carnet supprimer 0 ; echo $?
carnet supprimer 99 ; echo $?
carnet supprimer abc ; echo $?
carnet supprimer -1 ; echo $?
CARNET_FICHIER=/tmp/essai-carnet/absent.json carnet supprimer 1 ; echo $?; ls /tmp/essai-carnet/absent.json
```

**À constater**

od -c de lister = « 1. a\n2. b\nc\n3. trois\n ». supprimer 2 → « Note 2 supprimée. » code 0, puis lister = « 1. a / 2. trois » (renumérotation). Numéros 0/99 : code 1 citant le numéro, carnet inchangé (md5 identique). abc/-1/sans argument : code 2. Carnet absent : code 1 et aucun fichier créé.

## T10 — Consulter l'aide et les codes de sortie

Sessions : 01, 05

**Avant de commencer.** Aucun.

**À faire**

1. Aide générale, aide d'une sous-commande, usages incorrects

```sh
carnet --help ; echo $?
carnet ajouter --help ; echo $?
carnet --version ; echo $?
carnet ; echo $?
carnet bidule ; echo $?
python -m carnet --version ; echo $?
```

**À constater**

--help et -h : code 0 avec la liste des commandes. --version : « carnet 0.2.0 » code 0. Sans commande ou commande inconnue : code 2 avec l'usage sur stderr. python -m carnet --version identique. docs/GUIDE.md documente chaque commande avec un exemple rejoué par les tests.
