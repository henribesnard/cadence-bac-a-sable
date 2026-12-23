"""Tests du verrou du carnet pour les ajouts simultanés (session 08, retour 2).

Les sous-processus reçoivent l'environnement du test, donc `CARNET_FICHIER` sous
`tmp_path` (fixture `carnet_isole`), et ont tous un `timeout`.
"""

import fcntl
import json
import os
import shutil
import subprocess
import time
from pathlib import Path

import pytest

from carnet import storage
from carnet.cli import main

DELAI_SOUS_PROCESSUS = 60


def commande_carnet() -> str:
    """Chemin de la commande installée `carnet`."""
    chemin = shutil.which("carnet")
    assert chemin is not None, "la commande `carnet` n'est pas installée (pip install -e .)"
    return chemin


def lancer(*arguments: str) -> subprocess.Popen:
    """Lance `carnet ARGUMENTS` en arrière-plan, sorties capturées."""
    return subprocess.Popen(
        [commande_carnet(), *arguments],
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
    )


def carnet(*arguments: str) -> subprocess.CompletedProcess:
    """Lance `carnet ARGUMENTS` et attend la fin, avec un délai maximal."""
    return subprocess.run(
        [commande_carnet(), *arguments], capture_output=True, timeout=DELAI_SOUS_PROCESSUS
    )


def textes_du_carnet(chemin: Path) -> list[str]:
    """Textes enregistrés dans le fichier du carnet, lus directement."""
    return [note["texte"] for note in json.loads(chemin.read_text(encoding="utf-8"))]


class VerrouTenu:
    """Tient un verrou exclusif `fcntl.flock` sur le fichier de verrou du carnet.

    `flock` verrouille une description de fichier ouverte : un sous-processus, ou
    un second `open` dans ce processus, est bloqué tant que celle-ci est tenue.
    """

    def __init__(self, chemin: Path):
        self.chemin = chemin
        self.flux = None

    def __enter__(self):
        self.chemin.parent.mkdir(parents=True, exist_ok=True)
        self.flux = open(self.chemin, "a")
        fcntl.flock(self.flux, fcntl.LOCK_EX)
        return self

    def relacher(self):
        if self.flux is not None:
            fcntl.flock(self.flux, fcntl.LOCK_UN)
            self.flux.close()
            self.flux = None

    def __exit__(self, *exc):
        self.relacher()


@pytest.fixture
def chemin_verrou(carnet_isole):
    return carnet_isole.parent / f".{carnet_isole.name}.lock"


# --- Critère 1 : 30 ajouts parallèles, répétés 4 fois -------------------------


@pytest.mark.parametrize("repetition", range(4))
def test_retour_2_trente_ajouts_paralleles(carnet_isole, repetition):
    processus = [lancer("ajouter", f"note {i}") for i in range(1, 31)]
    codes = []
    for p in processus:
        p.communicate(timeout=DELAI_SOUS_PROCESSUS)
        codes.append(p.returncode)
    assert codes == [0] * 30
    textes = textes_du_carnet(carnet_isole)
    assert len(textes) == 30
    assert sorted(textes) == sorted(f"note {i}" for i in range(1, 31))


# --- Critère 2 : attente déterministe derrière un verrou tenu -----------------


def test_retour_2_ajout_attend_le_verrou(carnet_isole, chemin_verrou):
    """Reproduction certaine du retour 2 : sans verrou, l'ajout finit tout de suite."""
    with VerrouTenu(chemin_verrou) as verrou:
        processus = lancer("ajouter", "attendue")
        time.sleep(1)
        en_cours = processus.poll() is None
        ecrit_pendant_le_verrou = carnet_isole.exists()
        verrou.relacher()
        sortie, erreur = processus.communicate(timeout=DELAI_SOUS_PROCESSUS)
    assert en_cours, "carnet ajouter n'a pas attendu le verrou"
    assert not ecrit_pendant_le_verrou
    assert processus.returncode == 0, erreur
    assert textes_du_carnet(carnet_isole) == ["attendue"]


def test_ajout_attend_puis_garde_les_notes_existantes(carnet_isole, chemin_verrou):
    assert carnet("ajouter", "première").returncode == 0
    with VerrouTenu(chemin_verrou) as verrou:
        processus = lancer("ajouter", "seconde")
        time.sleep(0.5)
        assert processus.poll() is None
        verrou.relacher()
        processus.communicate(timeout=DELAI_SOUS_PROCESSUS)
    assert processus.returncode == 0
    assert textes_du_carnet(carnet_isole) == ["première", "seconde"]


# --- Critère 3 : délai dépassé -------------------------------------------------


def test_delai_par_defaut_vaut_10_secondes():
    assert storage.LOCK_TIMEOUT == 10


def test_delai_depasse_code_1_et_carnet_intact(
    carnet_isole, chemin_verrou, monkeypatch, capsys
):
    assert main(["ajouter", "avant"]) == 0
    original = carnet_isole.read_bytes()
    capsys.readouterr()
    monkeypatch.setattr(storage, "LOCK_TIMEOUT", 0.3)
    with VerrouTenu(chemin_verrou):
        debut = time.monotonic()
        code = main(["ajouter", "trop tard"])
        duree = time.monotonic() - debut
    capture = capsys.readouterr()
    assert code == 1
    assert capture.out == ""
    assert "occupé par une autre commande" in capture.err
    assert "rien n'a été modifié" in capture.err
    assert 0.3 <= duree < 5
    assert carnet_isole.read_bytes() == original


def test_delai_depasse_carnet_absent_non_cree(
    carnet_isole, chemin_verrou, monkeypatch, capsys
):
    monkeypatch.setattr(storage, "LOCK_TIMEOUT", 0.2)
    with VerrouTenu(chemin_verrou):
        assert main(["ajouter", "trop tard"]) == 1
    assert "occupé" in capsys.readouterr().err
    assert not carnet_isole.exists()


# --- Critère 4 : fichier de verrou, format inchangé ---------------------------


def test_fichier_de_verrou_voisin_cree_et_conserve(carnet_isole, chemin_verrou):
    assert storage.lock_path() == chemin_verrou
    assert not chemin_verrou.exists()
    assert carnet("ajouter", "une").returncode == 0
    assert chemin_verrou.is_file()
    assert carnet("ajouter", "deux").returncode == 0
    assert chemin_verrou.is_file()
    assert sorted(os.listdir(carnet_isole.parent)) == [chemin_verrou.name, carnet_isole.name]


def test_fichier_de_verrou_dans_un_dossier_cree_au_besoin(monkeypatch, tmp_path):
    carnet = tmp_path / "a" / "b" / "mes-notes.json"
    monkeypatch.setenv("CARNET_FICHIER", str(carnet))
    storage.add_note("x")
    assert storage.lock_path() == tmp_path / "a" / "b" / ".mes-notes.json.lock"
    assert storage.lock_path().is_file()


def test_fichier_de_verrou_a_l_emplacement_xdg(monkeypatch, tmp_path):
    monkeypatch.delenv("CARNET_FICHIER")
    storage.add_note("x")
    assert (tmp_path / "xdg-data" / "carnet" / ".notes.json.lock").is_file()


def test_droits_du_fichier_de_verrou(carnet_isole, chemin_verrou):
    ancien = os.umask(0o022)
    try:
        storage.add_note("x")
    finally:
        os.umask(ancien)
    assert chemin_verrou.stat().st_mode & 0o777 == 0o644


def test_format_json_inchange(carnet_isole):
    storage.add_note("é")
    storage.add_note("deux")
    assert carnet_isole.read_bytes() == (
        b'[\n  {\n    "texte": "\xc3\xa9"\n  },\n  {\n    "texte": "deux"\n  }\n]\n'
    )


# --- Critère 5 : les lectures ne prennent pas le verrou -----------------------


def test_lectures_non_bloquees_par_le_verrou(carnet_isole, chemin_verrou, tmp_path):
    assert carnet("ajouter", "une note").returncode == 0
    export = tmp_path / "export.md"
    with VerrouTenu(chemin_verrou):
        debut = time.monotonic()
        lister = subprocess.run(
            [commande_carnet(), "lister"], capture_output=True, timeout=5
        )
        chercher = subprocess.run(
            [commande_carnet(), "chercher", "note"], capture_output=True, timeout=5
        )
        exporter = subprocess.run(
            [commande_carnet(), "exporter", str(export)], capture_output=True, timeout=5
        )
        duree = time.monotonic() - debut
    assert lister.returncode == 0 and lister.stdout in ("une note\n".encode(), "1. une note\n".encode())
    assert chercher.returncode == 0 and chercher.stdout == "une note\n".encode()
    assert exporter.returncode == 0, exporter.stderr
    assert export.is_file()
    assert duree < 5


# --- Critère 6 : fichier de verrou impossible à ouvrir ------------------------


def test_verrou_impossible_a_ouvrir(carnet_isole, chemin_verrou, capsys):
    carnet_isole.write_bytes(b"[]\n")
    chemin_verrou.mkdir()
    code = main(["ajouter", "x"])
    capture = capsys.readouterr()
    assert code == 1
    assert capture.out == ""
    assert "impossible d'ouvrir le fichier de verrou" in capture.err
    assert "rien n'a été modifié" in capture.err
    assert carnet_isole.read_bytes() == b"[]\n"
    assert chemin_verrou.is_dir()


def test_verrou_impossible_a_ouvrir_en_sous_processus(carnet_isole, chemin_verrou):
    chemin_verrou.mkdir()
    resultat = carnet("ajouter", "x")
    assert resultat.returncode == 1
    assert "impossible d'ouvrir le fichier de verrou" in resultat.stderr.decode("utf-8")
    assert not carnet_isole.exists()


def test_erreur_de_flock_inattendue(carnet_isole, monkeypatch):
    def echoue(descripteur, operation):
        raise OSError(37, "Plus de verrou disponible")

    monkeypatch.setattr(storage.fcntl, "flock", echoue)
    with pytest.raises(storage.StorageError, match="impossible de verrouiller"):
        storage.add_note("x")
    assert not carnet_isole.exists()


# --- Critère 7 : fonction publique update_notes -------------------------------


def test_update_notes_est_publique_et_documentee():
    assert callable(storage.update_notes)
    assert storage.update_notes.__doc__ and "verrou" in storage.update_notes.__doc__


def test_add_note_utilise_update_notes(carnet_isole, monkeypatch):
    appels = []
    original = storage.update_notes

    def espion(transform):
        appels.append(transform)
        return original(transform)

    monkeypatch.setattr(storage, "update_notes", espion)
    storage.add_note("x")
    assert len(appels) == 1
    assert textes_du_carnet(carnet_isole) == ["x"]


def test_update_notes_lit_modifie_ecrit(carnet_isole):
    storage.add_note("a")
    storage.add_note("b")
    resultat = storage.update_notes(lambda textes: [t.upper() for t in textes])
    assert resultat == ["A", "B"]
    assert storage.load_notes() == ["A", "B"]


def test_update_notes_tient_le_verrou_pendant_la_modification(carnet_isole, chemin_verrou):
    observe = {}

    def transform(textes):
        with open(chemin_verrou, "a") as autre:
            try:
                fcntl.flock(autre, fcntl.LOCK_EX | fcntl.LOCK_NB)
                observe["libre"] = True
            except BlockingIOError:
                observe["libre"] = False
        return textes + ["x"]

    storage.update_notes(transform)
    assert observe == {"libre": False}


def test_update_notes_relache_le_verrou_apres_une_erreur(carnet_isole, chemin_verrou):
    storage.add_note("a")
    original = carnet_isole.read_bytes()

    def echoue(textes):
        raise ValueError("refus")

    with pytest.raises(ValueError):
        storage.update_notes(echoue)
    assert carnet_isole.read_bytes() == original
    with open(chemin_verrou, "a") as autre:
        fcntl.flock(autre, fcntl.LOCK_EX | fcntl.LOCK_NB)


def test_update_notes_relache_le_verrou_si_carnet_invalide(carnet_isole, chemin_verrou):
    carnet_isole.write_bytes(b"pas du json")
    with pytest.raises(storage.StorageError, match="JSON valide"):
        storage.add_note("x")
    assert carnet_isole.read_bytes() == b"pas du json"
    with open(chemin_verrou, "a") as autre:
        fcntl.flock(autre, fcntl.LOCK_EX | fcntl.LOCK_NB)


def test_aucune_fuite_de_descripteur(carnet_isole):
    storage.add_note("amorce")
    avant = len(os.listdir("/proc/self/fd"))
    for i in range(20):
        storage.add_note(f"n{i}")
    assert len(os.listdir("/proc/self/fd")) == avant
