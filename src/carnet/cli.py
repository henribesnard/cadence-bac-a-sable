"""Interface en ligne de commande du carnet.

Codes de sortie : 0 en cas de succès, 1 pour une erreur d'exécution,
2 pour un usage incorrect (comportement par défaut d'`argparse`).
"""

import argparse
import sys
from importlib.metadata import version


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
    parser.add_subparsers(
        dest="commande",
        required=True,
        metavar="commande",
        title="commandes",
    )
    return parser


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
