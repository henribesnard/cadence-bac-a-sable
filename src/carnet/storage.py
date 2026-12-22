"""Stockage des notes du carnet.

Emplacement du fichier, dans l'ordre :

1. `CARNET_FICHIER` s'il est défini et non vide ;
2. `$XDG_DATA_HOME/carnet/notes.json` si `XDG_DATA_HOME` est défini et non vide ;
3. `~/.local/share/carnet/notes.json`.

Format : JSON encodé en UTF-8 (caractères non ASCII écrits tels quels), une liste
ordonnée d'objets `{"texte": "..."}`, dans l'ordre de saisie. Un fichier absent
vaut carnet vide.
"""

import json
import os
import tempfile
from pathlib import Path

ENCODING = "utf-8"


class StorageError(Exception):
    """Le carnet ne peut être ni lu ni écrit ; le message est en français."""


def notes_path() -> Path:
    """Renvoie le chemin du fichier de stockage, selon l'environnement."""
    fichier = os.environ.get("CARNET_FICHIER")
    if fichier:
        return Path(fichier)
    xdg_data_home = os.environ.get("XDG_DATA_HOME")
    base = Path(xdg_data_home) if xdg_data_home else Path.home() / ".local" / "share"
    return base / "carnet" / "notes.json"


def load_notes() -> list[str]:
    """Renvoie les textes des notes dans l'ordre de saisie.

    Lève `StorageError` si le fichier est illisible, n'est pas du JSON valide ou
    n'a pas la structure attendue. Le fichier n'est jamais modifié.
    """
    chemin = notes_path()
    try:
        contenu = chemin.read_bytes()
    except FileNotFoundError:
        return []
    except OSError as erreur:
        raise StorageError(
            f"impossible de lire le carnet « {chemin} » : {erreur.strerror or erreur}"
        ) from erreur
    try:
        donnees = json.loads(contenu.decode(ENCODING))
    except UnicodeDecodeError as erreur:
        raise StorageError(
            f"le carnet « {chemin} » n'est pas encodé en UTF-8"
        ) from erreur
    except json.JSONDecodeError as erreur:
        raise StorageError(
            f"le carnet « {chemin} » n'est pas un JSON valide "
            f"(ligne {erreur.lineno}, colonne {erreur.colno})"
        ) from erreur
    if not isinstance(donnees, list) or not all(
        isinstance(note, dict) and isinstance(note.get("texte"), str)
        for note in donnees
    ):
        raise StorageError(
            f"le carnet « {chemin} » n'a pas la structure attendue "
            "(liste d'objets {\"texte\": ...})"
        )
    return [note["texte"] for note in donnees]


def _write_notes(chemin: Path, textes: list[str]) -> None:
    """Écrit les notes de façon atomique : fichier temporaire puis `os.replace`."""
    try:
        contenu = json.dumps(
            [{"texte": texte} for texte in textes], ensure_ascii=False, indent=2
        ).encode(ENCODING) + b"\n"
    except UnicodeEncodeError as erreur:
        raise StorageError("la note contient des caractères non encodables en UTF-8") from erreur
    try:
        chemin.parent.mkdir(parents=True, exist_ok=True)
        descripteur, temporaire = tempfile.mkstemp(
            dir=chemin.parent, prefix=f".{chemin.name}.", suffix=".tmp"
        )
    except OSError as erreur:
        raise StorageError(
            f"impossible d'écrire le carnet « {chemin} » : {erreur.strerror or erreur}"
        ) from erreur
    try:
        with os.fdopen(descripteur, "wb") as flux:
            flux.write(contenu)
            flux.flush()
            os.fsync(flux.fileno())
        os.replace(temporaire, chemin)
    except OSError as erreur:
        try:
            os.unlink(temporaire)
        except OSError:
            pass
        raise StorageError(
            f"impossible d'écrire le carnet « {chemin} » : {erreur.strerror or erreur}"
        ) from erreur


def add_note(texte: str) -> None:
    """Ajoute une note à la fin du carnet.

    Le carnet existant est d'abord relu : s'il est invalide, `StorageError` est
    levée et le fichier reste intact.
    """
    textes = load_notes()
    textes.append(texte)
    _write_notes(notes_path(), textes)
