"""Export des notes du carnet en Markdown.

Format produit :

    # Carnet de notes

    ## Note 1

    texte exact de la première note

    ## Note 2

    texte exact de la deuxième note

Le texte de chaque note est recopié sans échappement ni `strip`. Le document se
termine par un saut de ligne ; un carnet vide ne donne que le titre.

L'écriture du fichier d'export est atomique (`write_atomically`) : un fichier
existant est remplacé entièrement ou laissé intact en cas d'erreur.
"""

import errno
import os
import secrets
import stat
from pathlib import Path

TITLE = "# Carnet de notes"


def render_markdown(notes: list[str]) -> str:
    """Renvoie le document Markdown des notes, dans l'ordre reçu.

    Fonction pure : la liste reçue n'est pas modifiée.
    """
    sections = "".join(
        f"\n## Note {numero}\n\n{texte}\n" for numero, texte in enumerate(notes, start=1)
    )
    return f"{TITLE}\n{sections}"


class NotRegularFileError(OSError):
    """La destination existe mais n'est pas un fichier ordinaire."""


def _temporary_name(cible: Path) -> Path:
    """Nom caché et aléatoire, dans le dossier de `cible` : `.<nom>.<aléa>.tmp`."""
    return cible.with_name(f".{cible.name}.{secrets.token_hex(8)}.tmp")


def write_atomically(cible: Path, contenu: bytes) -> None:
    """Remplace `cible` par `contenu`, entièrement ou pas du tout.

    `cible` est résolue (liens symboliques suivis) : un lien symbolique reste un
    lien et c'est sa cible qui est remplacée. Une cible existante qui n'est pas un
    fichier ordinaire (dossier, tube nommé…) est refusée par
    `NotRegularFileError`, sans être ouverte.

    Le contenu est écrit dans un fichier temporaire caché du dossier de la cible
    résolue, créé avec les droits d'une création ordinaire (`0o666` moins le
    `umask`), puis `fsync` et renommé sur la cible par `os.replace`. En cas
    d'erreur (`OSError`, levée telle quelle), le temporaire est supprimé : la cible
    garde son ancien contenu, ou n'est pas créée si elle n'existait pas.
    """
    try:
        reelle = cible.resolve()
    except RuntimeError as erreur:
        # Boucle de liens symboliques (Python 3.12).
        raise OSError(errno.ELOOP, os.strerror(errno.ELOOP), str(cible)) from erreur
    try:
        mode = os.stat(reelle).st_mode
    except FileNotFoundError:
        pass
    else:
        if not stat.S_ISREG(mode):
            raise NotRegularFileError(
                errno.EINVAL, "ce n'est pas un fichier ordinaire", str(cible)
            )

    drapeaux = os.O_WRONLY | os.O_CREAT | os.O_EXCL | getattr(os, "O_CLOEXEC", 0)
    drapeaux |= getattr(os, "O_BINARY", 0)
    while True:
        temporaire = _temporary_name(reelle)
        try:
            descripteur = os.open(temporaire, drapeaux, 0o666)
        except FileExistsError:
            continue
        break
    try:
        try:
            reste = memoryview(contenu)
            while reste:
                reste = reste[os.write(descripteur, reste):]
            os.fsync(descripteur)
        finally:
            os.close(descripteur)
        os.replace(temporaire, reelle)
    except BaseException:
        try:
            os.unlink(temporaire)
        except OSError:
            pass
        raise
