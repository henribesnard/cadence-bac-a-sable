"""Stockage des notes du carnet.

Emplacement du fichier, dans l'ordre :

1. `CARNET_FICHIER` s'il est défini et non vide ;
2. `$XDG_DATA_HOME/carnet/notes.json` si `XDG_DATA_HOME` est défini et non vide ;
3. `~/.local/share/carnet/notes.json`.

Format : JSON encodé en UTF-8 (caractères non ASCII écrits tels quels), une liste
ordonnée d'objets `{"texte": "..."}`, dans l'ordre de saisie. Un fichier absent
vaut carnet vide.

Écritures concurrentes : toute modification passe par `update_notes`, qui prend un
verrou exclusif (`fcntl.flock`) sur le fichier `.<nom du carnet>.lock`, voisin du
carnet, et attend son tour au plus `LOCK_TIMEOUT` secondes. Les lectures ne prennent
pas le verrou : l'écriture étant atomique, elles voient l'ancien ou le nouveau
contenu. POSIX seulement.
"""

import errno
import fcntl
import json
import os
import tempfile
import time
from collections.abc import Callable
from pathlib import Path

ENCODING = "utf-8"

LOCK_TIMEOUT = 10.0
"""Délai maximal d'attente du verrou du carnet, en secondes."""

LOCK_RETRY_INTERVAL = 0.05
"""Intervalle entre deux tentatives de prise du verrou, en secondes."""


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


def lock_path() -> Path:
    """Renvoie le chemin du fichier de verrou : `.<nom du carnet>.lock`, voisin du carnet."""
    chemin = notes_path()
    return chemin.parent / f".{chemin.name}.lock"


def _acquire_lock(verrou: Path) -> int:
    """Ouvre `verrou` (créé au besoin) et y prend un verrou exclusif.

    Retente toutes les `LOCK_RETRY_INTERVAL` secondes jusqu'à `LOCK_TIMEOUT`.
    Renvoie le descripteur, à fermer pour relâcher le verrou. Lève `StorageError`
    si le fichier ne peut pas être ouvert ou si le délai est dépassé. Le fichier de
    verrou n'est jamais supprimé : le supprimer ouvrirait une course entre deux
    processus.
    """
    try:
        verrou.parent.mkdir(parents=True, exist_ok=True)
        descripteur = os.open(verrou, os.O_RDWR | os.O_CREAT | os.O_CLOEXEC, 0o666)
    except OSError as erreur:
        raise StorageError(
            f"impossible d'ouvrir le fichier de verrou « {verrou} » : "
            f"{erreur.strerror or erreur} ; rien n'a été modifié"
        ) from erreur
    echeance = time.monotonic() + LOCK_TIMEOUT
    try:
        while True:
            try:
                fcntl.flock(descripteur, fcntl.LOCK_EX | fcntl.LOCK_NB)
                return descripteur
            except OSError as erreur:
                if erreur.errno not in (errno.EWOULDBLOCK, errno.EAGAIN, errno.EACCES):
                    raise StorageError(
                        f"impossible de verrouiller « {verrou} » : "
                        f"{erreur.strerror or erreur} ; rien n'a été modifié"
                    ) from erreur
            restant = echeance - time.monotonic()
            if restant <= 0:
                raise StorageError(
                    f"le carnet « {notes_path()} » est occupé par une autre commande "
                    f"depuis plus de {LOCK_TIMEOUT:g} secondes (verrou « {verrou} ») ; "
                    "rien n'a été modifié, réessayez plus tard"
                )
            time.sleep(min(LOCK_RETRY_INTERVAL, restant))
    except BaseException:
        os.close(descripteur)
        raise


def update_notes(transform: Callable[[list[str]], list[str]]) -> list[str]:
    """Modifie le carnet sous verrou exclusif : lecture, modification, écriture.

    1. prend le verrou `lock_path()` (attente au plus `LOCK_TIMEOUT` secondes) ;
    2. relit le carnet (`load_notes`) ;
    3. appelle `transform(textes)`, qui renvoie la nouvelle liste des textes
       (elle peut modifier et renvoyer la liste reçue) ;
    4. écrit le résultat de façon atomique ;
    5. relâche le verrou, y compris si une étape a échoué.

    Renvoie la liste écrite. Lève `StorageError` (message en français) si le verrou
    ne peut pas être pris, si le carnet est invalide ou s'il ne peut pas être écrit ;
    le carnet reste alors intact. Une exception levée par `transform` remonte telle
    quelle, sans écriture. À utiliser pour toute modification du carnet, afin que
    deux commandes simultanées ne perdent pas de notes.
    """
    descripteur = _acquire_lock(lock_path())
    try:
        textes = transform(load_notes())
        _write_notes(notes_path(), textes)
        return textes
    finally:
        os.close(descripteur)


def add_note(texte: str) -> None:
    """Ajoute une note à la fin du carnet, sous verrou (`update_notes`).

    Le carnet existant est d'abord relu : s'il est invalide, `StorageError` est
    levée et le fichier reste intact.
    """

    def ajouter(textes: list[str]) -> list[str]:
        textes.append(texte)
        return textes

    update_notes(ajouter)


class NoteNotFoundError(StorageError):
    """Le numéro demandé ne désigne aucune note du carnet ; message en français."""


def _check_position(numero: int, textes: list[str]) -> None:
    """Lève `NoteNotFoundError` si `numero` n'est pas dans 1..len(textes)."""
    if 1 <= numero <= len(textes):
        return
    if not textes:
        etat = "le carnet est vide"
    elif len(textes) == 1:
        etat = "le carnet contient 1 note"
    else:
        etat = f"le carnet contient {len(textes)} notes, numérotées de 1 à {len(textes)}"
    raise NoteNotFoundError(f"aucune note numéro {numero} : {etat} ; rien n'a été modifié")


def delete_note(numero: int) -> str:
    """Supprime la note de position `numero` (1 = première saisie) et renvoie son texte.

    Le numéro est la position dans l'ordre de saisie, celle qu'affiche `carnet lister`
    (décision Q12, option A) ; les notes suivantes avancent d'un rang.

    Le carnet est d'abord lu sans verrou : un carnet invalide (`StorageError`) ou un
    numéro hors de 1..N (`NoteNotFoundError`) est signalé sans prendre le verrou, donc
    sans créer ni le carnet, ni son dossier, ni le fichier de verrou. La suppression
    elle-même passe par `update_notes`, qui relit le carnet sous verrou et revérifie le
    numéro avant toute écriture ; en cas d'erreur, le fichier reste intact.
    """
    _check_position(numero, load_notes())
    supprime: list[str] = []

    def supprimer(textes: list[str]) -> list[str]:
        _check_position(numero, textes)
        supprime.append(textes.pop(numero - 1))
        return textes

    update_notes(supprimer)
    return supprime[0]
