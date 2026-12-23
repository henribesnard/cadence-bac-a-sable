"""Interface en ligne de commande du carnet.

Codes de sortie : 0 en cas de succès, 1 pour une erreur d'exécution,
2 pour un usage incorrect (comportement par défaut d'`argparse`).
"""

import argparse
import os
import re
import sys
from importlib.metadata import version
from pathlib import Path

from carnet import storage
from carnet.export import NotRegularFileError, render_markdown, write_atomically
from carnet.search import search_notes


def build_parser() -> argparse.ArgumentParser:
    """Construit l'analyseur d'arguments de la commande `carnet`."""
    parser = argparse.ArgumentParser(
        prog="carnet",
        description="Carnet de notes en ligne de commande.",
        add_help=False,
    )
    parser.add_argument(
        "-h",
        "--help",
        action="help",
        help="affiche cette aide et quitte",
    )
    parser.add_argument(
        "--version",
        action="version",
        version=f"carnet {version('carnet')}",
        help="affiche la version du carnet et quitte",
    )
    commandes = parser.add_subparsers(
        dest="commande",
        required=True,
        metavar="commande",
        title="commandes",
    )

    ajouter = commandes.add_parser(
        "ajouter",
        help="ajoute une note au carnet",
        description="Ajoute une note au carnet. Le texte est enregistré tel quel.",
    )
    ajouter.add_argument("texte", help="texte de la note (non vide)")
    ajouter.set_defaults(func=run_ajouter, parser=ajouter)

    lister = commandes.add_parser(
        "lister",
        help="affiche toutes les notes dans l'ordre de saisie",
        description=(
            "Affiche toutes les notes, dans l'ordre de saisie, chacune précédée de "
            "son numéro (« 1. », « 2. »…). Ce numéro est celui qu'attend "
            "`carnet supprimer`."
        ),
    )
    lister.set_defaults(func=run_lister, parser=lister)

    chercher = commandes.add_parser(
        "chercher",
        help="affiche les notes qui contiennent un terme",
        description=(
            "Affiche, dans l'ordre de saisie, les notes qui contiennent le terme "
            "comme sous-chaîne, sans tenir compte de la casse. Les accents ne sont "
            "pas normalisés."
        ),
    )
    chercher.add_argument("terme", help="terme cherché (non vide)")
    chercher.set_defaults(func=run_chercher, parser=chercher)

    exporter = commandes.add_parser(
        "exporter",
        help="écrit toutes les notes dans un fichier Markdown",
        description=(
            "Écrit toutes les notes, dans l'ordre de saisie, dans un fichier "
            "Markdown encodé en UTF-8. Un fichier existant est remplacé "
            "entièrement, ou laissé intact en cas d'erreur ; le dossier parent "
            "doit exister."
        ),
    )
    exporter.add_argument("chemin", help="chemin du fichier Markdown à écrire")
    exporter.set_defaults(func=run_exporter, parser=exporter)

    supprimer = commandes.add_parser(
        "supprimer",
        help="supprime une note par son numéro",
        description=(
            "Supprime la note qui porte ce numéro dans `carnet lister`, sans "
            "demander de confirmation. Les notes suivantes avancent d'un rang."
        ),
    )
    supprimer.add_argument(
        "numero",
        type=note_number,
        help="numéro de la note, tel qu'affiché par `carnet lister`",
    )
    supprimer.set_defaults(func=run_supprimer, parser=supprimer)
    return parser


NUMERO = re.compile(r"[0-9]+")


def note_number(valeur: str) -> int:
    """Convertit l'argument de `supprimer` en entier positif ou nul.

    Seuls les chiffres ASCII sont acceptés : `abc`, `1.5`, `-1`, `+1` ou ` 1` sont
    refusés (`argparse.ArgumentTypeError`, code 2). `0` est accepté ici et refusé
    ensuite comme numéro inexistant (code 1).
    """
    if not NUMERO.fullmatch(valeur):
        raise argparse.ArgumentTypeError(
            f"numéro de note invalide : « {valeur} » (entier positif attendu)"
        )
    return int(valeur)


def report_error(message: str) -> int:
    """Écrit un message d'erreur d'exécution sur la sortie d'erreur ; renvoie 1."""
    print(f"carnet : erreur : {message}", file=sys.stderr)
    return 1


def _resolved(chemin: Path) -> Path:
    """Chemin absolu, liens symboliques suivis et `..` normalisés.

    En cas de boucle de liens, se rabat sur le chemin absolu normalisé.
    """
    try:
        return chemin.resolve()
    except (OSError, RuntimeError):
        return Path(os.path.abspath(chemin))


def is_notes_file(chemin: Path) -> bool:
    """Indique si `chemin` désigne le fichier du carnet (`storage.notes_path()`).

    Vrai si les deux chemins résolus sont égaux (même si le carnet n'existe pas
    encore), ou si les deux fichiers existent et sont le même fichier (lien
    physique).
    """
    carnet = storage.notes_path()
    if _resolved(chemin) == _resolved(carnet):
        return True
    try:
        return os.path.samefile(chemin, carnet)
    except OSError:
        return False


def run_ajouter(args: argparse.Namespace) -> int:
    """Sous-commande `ajouter` : enregistre le texte reçu, sans le modifier."""
    if not args.texte.strip():
        args.parser.print_usage(sys.stderr)
        print(
            "carnet ajouter : erreur : le texte de la note ne peut pas être vide",
            file=sys.stderr,
        )
        return 2
    try:
        storage.add_note(args.texte)
    except storage.StorageError as erreur:
        return report_error(str(erreur))
    print("Note ajoutée.")
    return 0


def run_lister(args: argparse.Namespace) -> int:
    """Sous-commande `lister` : écrit `N. texte` et un saut de ligne pour chaque note.

    N est la position dans l'ordre de saisie, à partir de 1. Une note multiligne
    n'a le numéro que sur sa première ligne.
    """
    try:
        textes = storage.load_notes()
    except storage.StorageError as erreur:
        return report_error(str(erreur))
    for numero, texte in enumerate(textes, start=1):
        sys.stdout.write(f"{numero}. {texte}\n")
    return 0


def run_chercher(args: argparse.Namespace) -> int:
    """Sous-commande `chercher` : écrit le texte des notes trouvées, sans numéro."""
    if not args.terme.strip():
        args.parser.print_usage(sys.stderr)
        print(
            "carnet chercher : erreur : le terme cherché ne peut pas être vide",
            file=sys.stderr,
        )
        return 2
    try:
        textes = storage.load_notes()
    except storage.StorageError as erreur:
        return report_error(str(erreur))
    for texte in search_notes(textes, args.terme):
        sys.stdout.write(texte + "\n")
    return 0


def run_exporter(args: argparse.Namespace) -> int:
    """Sous-commande `exporter` : écrit le carnet en Markdown dans `chemin`.

    L'export vers le fichier du carnet lui-même est refusé (code 1). Le carnet
    est lu et le document encodé avant toute écriture. L'écriture est atomique
    (`write_atomically`) : en cas d'erreur, une destination existante garde son
    contenu et une destination absente n'est pas créée. Une destination qui n'est
    pas un fichier ordinaire est refusée (code 1). Aucun dossier n'est créé.
    """
    if not args.chemin:
        args.parser.print_usage(sys.stderr)
        print(
            "carnet exporter : erreur : le chemin du fichier ne peut pas être vide",
            file=sys.stderr,
        )
        return 2
    chemin = Path(args.chemin)
    if is_notes_file(chemin):
        return report_error(
            f"« {args.chemin} » est le fichier du carnet ; "
            "export refusé pour ne pas écraser les notes"
        )
    try:
        textes = storage.load_notes()
    except storage.StorageError as erreur:
        return report_error(str(erreur))
    try:
        contenu = render_markdown(textes).encode(storage.ENCODING)
    except UnicodeEncodeError:
        return report_error("une note contient des caractères non encodables en UTF-8")
    if not chemin.parent.is_dir():
        return report_error(
            f"le dossier « {chemin.parent} » n'existe pas ou n'est pas un dossier ; "
            f"impossible d'écrire « {args.chemin} »"
        )
    try:
        write_atomically(chemin, contenu)
    except NotRegularFileError as erreur:
        return report_error(
            f"impossible d'écrire le fichier « {args.chemin} » : {erreur.strerror} "
            "(dossier, tube nommé ou fichier spécial) ; rien n'a été modifié"
        )
    except OSError as erreur:
        return report_error(
            f"impossible d'écrire le fichier « {args.chemin} » : "
            f"{erreur.strerror or erreur} ; la destination n'a pas été modifiée"
        )
    print(f"Notes exportées dans {args.chemin}.")
    return 0


def run_supprimer(args: argparse.Namespace) -> int:
    """Sous-commande `supprimer` : retire la note de position `numero`.

    Un numéro hors de 1..N, ou un carnet invalide, renvoie le code 1 sans modifier
    ni créer le carnet.
    """
    try:
        storage.delete_note(args.numero)
    except storage.StorageError as erreur:
        return report_error(str(erreur))
    print(f"Note {args.numero} supprimée.")
    return 0


def main(argv: list[str] | None = None) -> int:
    """Analyse les arguments et renvoie le code de sortie."""
    parser = build_parser()
    args = parser.parse_args(argv)
    handler = getattr(args, "func", None)
    if handler is None:
        parser.print_usage(sys.stderr)
        return 2
    return handler(args)


if __name__ == "__main__":
    sys.exit(main())
