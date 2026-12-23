# Guide utilisateur du carnet

`carnet` est un carnet de notes en ligne de commande. Il enregistre des notes de texte,
les affiche, les supprime, les cherche et les exporte en Markdown. Il fonctionne hors ligne et
n'utilise que la bibliothèque standard de Python.

## Lire les exemples

Les exemples sont des blocs de commandes que l'on peut coller tels quels dans un terminal :

- une ligne qui commence par `carnet` est une commande à taper ;
- les lignes de commentaire `# …` qui la suivent montrent ce qu'elle affiche (sortie
  standard ou sortie d'erreur) ; sans commentaire, la commande n'affiche rien ;
- une commande se termine par le code de sortie 0, sauf si sa ligne porte la mention
  `# code de sortie : N`.

Les exemples s'enchaînent dans l'ordre du guide, à partir d'un carnet vide, dans un même
répertoire de travail. Un test automatique (`tests/test_guide.py`) les rejoue tous et
vérifie leur sortie et leur code de sortie.

## Installation

Il faut Python 3.12 ou plus récent. Depuis la racine du dépôt cloné :

```bash
python -m pip install -e .
```

Cette commande installe le paquet `carnet` en mode éditable et déclare la commande
`carnet`. La commande `python -m carnet` est équivalente, si le dossier des scripts de
Python n'est pas dans le `PATH`.

Pour l'aide en ligne, tapez `carnet --help`, ou `carnet ajouter --help` pour une
sous-commande.

## Emplacement du fichier de notes

Toutes les notes sont enregistrées dans un seul fichier. Son emplacement est choisi dans
cet ordre :

1. la variable d'environnement `CARNET_FICHIER`, si elle est définie et non vide ;
2. `$XDG_DATA_HOME/carnet/notes.json`, si `XDG_DATA_HOME` est définie et non vide ;
3. sinon `~/.local/share/carnet/notes.json`.

Le fichier n'existe pas tant qu'aucune note n'a été ajoutée : un fichier absent vaut un
carnet vide. La première commande `carnet ajouter` le crée, avec ses dossiers parents.

À côté du carnet, `carnet ajouter` et `carnet supprimer` créent aussi un fichier de
verrou caché, du même nom précédé d'un point et suivi de `.lock` (`.notes.json.lock` pour
`notes.json`). Il sert à ce que plusieurs `carnet ajouter` ou `carnet supprimer` lancés en
même temps ne perdent aucune modification :
chacun attend son tour, **10 secondes au plus**. Au-delà, la commande renvoie le code 1
avec un message d'erreur et le carnet n'est pas modifié ; il suffit de la relancer. Ce
fichier vide n'est jamais supprimé par le carnet et ne doit pas l'être pendant qu'une
commande tourne. `carnet lister`, `carnet chercher` et `carnet exporter` n'attendent
jamais : ils lisent le carnet tel qu'il est. Le verrou suppose un système POSIX, comme
Linux, et un disque local ; il n'est pas garanti sur un partage réseau.

Pour utiliser un autre carnet le temps d'une commande, définissez `CARNET_FICHIER`
devant elle. Un chemin relatif part du répertoire courant :

```bash
CARNET_FICHIER=travail.json carnet ajouter "Préparer la réunion de lundi"
# Note ajoutée.
CARNET_FICHIER=travail.json carnet lister
# 1. Préparer la réunion de lundi
```

Pour changer de carnet pendant toute la session du terminal, exportez la variable :

```bash
export CARNET_FICHIER="$HOME/Documents/notes.json"
```

Le fichier est un document JSON encodé en UTF-8 : une liste d'objets
`{"texte": "..."}`, dans l'ordre de saisie. Il n'est pas nécessaire de le modifier à la
main.

## `carnet --version` — afficher la version

Affiche le nom et le numéro de version du carnet, déclaré dans `pyproject.toml`, puis
quitte.

```bash
carnet --version
# carnet …
```

La sortie a la forme `carnet X.Y.Z`, par exemple `carnet 0.2.0`.

## `carnet ajouter` — ajouter une note

`carnet ajouter TEXTE` ajoute une note à la fin du carnet. Le texte est enregistré tel
quel ; mettez-le entre guillemets s'il contient des espaces.

```bash
carnet ajouter "Acheter du pain"
# Note ajoutée.
carnet ajouter "Appeler Camille à 18 h"
# Note ajoutée.
carnet ajouter "Réserver le café de jeudi"
# Note ajoutée.
```

Un texte vide, ou fait seulement d'espaces, est refusé avec le code 2 (voir
[Codes de sortie](#codes-de-sortie)).

## `carnet lister` — afficher les notes

`carnet lister` affiche toutes les notes, dans l'ordre de saisie, chacune précédée de son
numéro, d'un point et d'une espace. Le numéro est la position de la note dans l'ordre de
saisie, à partir de 1 ; c'est lui qu'attend [`carnet supprimer`](#carnet-supprimer--supprimer-une-note).
Une note sur plusieurs lignes n'a le numéro que sur sa première ligne.

```bash
carnet lister
# 1. Acheter du pain
# 2. Appeler Camille à 18 h
# 3. Réserver le café de jeudi
```

Si le carnet est vide, la commande n'affiche rien et se termine avec le code 0 :

```bash
CARNET_FICHIER=vide.json carnet lister
```

## `carnet supprimer` — supprimer une note

`carnet supprimer NUMÉRO` supprime la note qui porte ce numéro dans `carnet lister`, sans
demander de confirmation. Les autres notes ne changent pas, mais celles qui suivaient la
note supprimée avancent d'un rang : relancez `carnet lister` avant une nouvelle
suppression.

```bash
carnet ajouter "Note à jeter"
# Note ajoutée.
carnet lister
# 1. Acheter du pain
# 2. Appeler Camille à 18 h
# 3. Réserver le café de jeudi
# 4. Note à jeter
carnet supprimer 4
# Note 4 supprimée.
carnet lister
# 1. Acheter du pain
# 2. Appeler Camille à 18 h
# 3. Réserver le café de jeudi
```

Un numéro qui ne désigne aucune note (`0`, ou plus grand que le nombre de notes) est
refusé avec le code 1 : rien n'est modifié, et un carnet absent n'est pas créé.

```bash
carnet supprimer 7  # code de sortie : 1
# carnet : erreur : aucune note numéro 7 : le carnet contient 3 notes, numérotées de 1 à 3 ; rien n'a été modifié
```

Un argument manquant ou qui n'est pas un entier positif (`abc`, `1.5`, `-1`) est un usage
incorrect : code 2, carnet inchangé.

## `carnet chercher` — chercher des notes

`carnet chercher TERME` affiche, dans l'ordre de saisie, le texte des notes qui
contiennent le terme, sans numéro. La casse est ignorée (« PAIN » trouve « pain ») mais les accents comptent :
« cafe » ne trouve pas « café ».

```bash
carnet chercher PAIN
# Acheter du pain
carnet chercher café
# Réserver le café de jeudi
carnet chercher cafe
```

Aucune note trouvée n'est pas une erreur : rien n'est affiché et le code de sortie est 0.
Un terme vide est refusé avec le code 2.

## `carnet exporter` — exporter en Markdown

`carnet exporter CHEMIN` écrit toutes les notes, dans l'ordre de saisie, dans un fichier
Markdown encodé en UTF-8. Le dossier qui doit contenir le fichier doit déjà exister :
`carnet` ne crée pas de dossier.

Un fichier existant est remplacé entièrement, ou laissé intact en cas d'erreur : l'export
est d'abord écrit dans un fichier temporaire caché du même dossier, puis renommé sur la
destination. Si l'écriture échoue (disque plein, taille de fichier limitée…), la commande
s'arrête avec le code 1, l'ancien contenu est conservé, aucun fichier temporaire ne reste
et une destination absente n'est pas créée. Le fichier écrit a les droits d'une création
ordinaire (par exemple `644` sous `umask 022`), y compris quand il en remplace un autre.
Si la destination est un lien symbolique, le lien est conservé et c'est le fichier qu'il
désigne qui est remplacé. Une destination qui existe sans être un fichier ordinaire
(dossier, tube nommé, périphérique comme `/dev/null`) est refusée avec le code 1, sans
rien modifier.

```bash
carnet exporter notes.md
# Notes exportées dans notes.md.
```

Le fichier `notes.md` obtenu :

```markdown
# Carnet de notes

## Note 1

Acheter du pain

## Note 2

Appeler Camille à 18 h

## Note 3

Réserver le café de jeudi
```

Un carnet vide donne un fichier qui ne contient que le titre `# Carnet de notes`.

L'export vers le fichier du carnet lui-même est refusé avec le code 1, pour ne pas
remplacer les notes par le Markdown : le carnet reste intact et aucun fichier n'est écrit
ni créé. Le refus vaut quelle que soit la façon de désigner le carnet (chemin relatif,
avec `..`, lien symbolique ou lien physique), et même si le carnet n'existe pas encore.

```bash
CARNET_FICHIER=travail.json carnet exporter travail.json  # code de sortie : 1
# carnet : erreur : « travail.json » est le fichier du carnet ; export refusé pour ne pas écraser les notes
CARNET_FICHIER=travail.json carnet lister
# 1. Préparer la réunion de lundi
```

## Codes de sortie

| Code | Signification |
| --- | --- |
| 0 | Succès. |
| 1 | Erreur d'exécution : fichier de notes illisible, fichier d'export impossible à écrire, export vers le fichier du carnet, numéro de note inexistant pour `carnet supprimer`. |
| 2 | Usage incorrect : commande ou argument manquant, texte ou terme vide, numéro de note qui n'est pas un entier positif. |

Les messages d'erreur sont écrits sur la sortie d'erreur. Les messages d'usage
incorrect produits par la bibliothèque `argparse` de Python restent en anglais.

Exemples d'usage incorrect (code 2) :

```bash
carnet  # code de sortie : 2
# usage: carnet [-h] [--version] commande ...
# carnet: error: the following arguments are required: commande
carnet ajouter ""  # code de sortie : 2
# usage: carnet ajouter [-h] texte
# carnet ajouter : erreur : le texte de la note ne peut pas être vide
carnet chercher "   "  # code de sortie : 2
# usage: carnet chercher [-h] terme
# carnet chercher : erreur : le terme cherché ne peut pas être vide
carnet supprimer abc  # code de sortie : 2
# usage: carnet supprimer [-h] numero
# carnet supprimer: error: argument numero: numéro de note invalide : « abc » (entier positif attendu)
```

Exemple d'erreur d'exécution (code 1) : le dossier de destination de l'export n'existe
pas. Aucun fichier ni dossier n'est créé.

```bash
carnet exporter archives/notes.md  # code de sortie : 1
# carnet : erreur : le dossier « archives » n'existe pas ou n'est pas un dossier ; impossible d'écrire « archives/notes.md »
```

## Fichier de notes illisible

Si le fichier de notes ne peut pas être lu (droits insuffisants, chemin qui désigne un
dossier), n'est pas encodé en UTF-8, n'est pas un JSON valide ou n'a pas la structure
attendue, chaque commande qui lit le carnet (`ajouter`, `lister`, `supprimer`,
`chercher`, `exporter`) s'arrête avec un message sur la sortie d'erreur et le code 1.

Le fichier n'est jamais modifié dans ce cas : `carnet ajouter` et `carnet supprimer`
refusent d'écrire plutôt que d'écraser des notes qu'ils ne savent pas lire. Corrigez ou déplacez le fichier, puis
recommencez.

Par exemple, en désignant comme carnet l'export Markdown créé plus haut :

```bash
CARNET_FICHIER=notes.md carnet lister  # code de sortie : 1
# carnet : erreur : le carnet « notes.md » n'est pas un JSON valide (ligne 1, colonne 1)
CARNET_FICHIER=notes.md carnet ajouter "Une note de plus"  # code de sortie : 1
# carnet : erreur : le carnet « notes.md » n'est pas un JSON valide (ligne 1, colonne 1)
CARNET_FICHIER=notes.md carnet supprimer 1  # code de sortie : 1
# carnet : erreur : le carnet « notes.md » n'est pas un JSON valide (ligne 1, colonne 1)
```
