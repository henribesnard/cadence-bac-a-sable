"""Tests de la numérotation de `lister` et de `carnet supprimer` (session 09, retour 4).

Le numéro est la position dans l'ordre de saisie, recalculée après chaque
suppression (décision Q12, option A). Les sous-processus reçoivent l'environnement
du test, donc `CARNET_FICHIER` sous `tmp_path` (fixture `carnet_isole`), et ont tous
un délai maximal.
"""

import fcntl
import json
import shutil
import subprocess
import time
from pathlib import Path

import pytest

from carnet import storage
from carnet.cli import main

DELAI_SOUS_PROCESSUS = 60
TEXTES = ["  Café — première\nsur deux lignes  ", "deuxième 😀", "troisième\t"]


def commande_carnet() -> str:
    """Chemin de la commande installée `carnet`."""
    chemin = shutil.which("carnet")
    assert chemin is not None, "la commande `carnet` n'est pas installée (pip install -e .)"
    return chemin


def carnet(*arguments: str) -> subprocess.CompletedProcess:
    """Lance `carnet ARGUMENTS` et renvoie le résultat en octets."""
    return subprocess.run(
        [commande_carnet(), *arguments], capture_output=True, timeout=DELAI_SOUS_PROCESSUS
    )


def ajouter(capsys, *textes: str) -> None:
    """Ajoute des notes par `main` et vide la capture."""
    for texte in textes:
        assert main(["ajouter", texte]) == 0
    capsys.readouterr()


def textes_du_carnet(chemin: Path) -> list[str]:
    """Textes enregistrés dans le fichier du carnet, lus directement."""
    return [note["texte"] for note in json.loads(chemin.read_text(encoding="utf-8"))]


def contenu_attendu(textes: list[str]) -> bytes:
    """Octets que le stockage écrit pour ces textes (format inchangé)."""
    return (
        json.dumps([{"texte": t} for t in textes], ensure_ascii=False, indent=2).encode()
        + b"\n"
    )


def chemin_verrou(carnet_isole: Path) -> Path:
    return carnet_isole.parent / f".{carnet_isole.name}.lock"


# --- Critère 10 : reproduction du retour 4 -------------------------------------


def test_retour_4_lister_numerote_et_supprimer_existe(carnet_isole, capsys):
    """Rejoue le retour 4 de `spec/retours-01.md`.

    Sur le code de `9274fc8`, `lister` n'affiche aucun numéro et `supprimer` est une
    sous-commande inconnue (`invalid choice`, code 2). Le test n'utilise que `main`
    pour pouvoir être rejoué sur ce code.
    """
    for texte in ("Acheter du pain", "Appeler Camille", "Réserver le café"):
        assert main(["ajouter", texte]) == 0
    capsys.readouterr()
    assert main(["lister"]) == 0
    assert capsys.readouterr().out == (
        "1. Acheter du pain\n2. Appeler Camille\n3. Réserver le café\n"
    )
    assert main(["supprimer", "2"]) == 0
    assert capsys.readouterr().out == "Note 2 supprimée.\n"
    assert main(["lister"]) == 0
    assert capsys.readouterr().out == "1. Acheter du pain\n2. Réserver le café\n"
    avant = carnet_isole.read_bytes()
    assert main(["supprimer", "5"]) == 1
    capture = capsys.readouterr()
    assert capture.out == ""
    assert "5" in capture.err and "aucune note" in capture.err
    assert carnet_isole.read_bytes() == avant


# --- Critère 2 : suppression d'une note existante -------------------------------


@pytest.mark.parametrize("numero", [1, 2, 3])
def test_supprimer_retire_la_note_et_garde_les_autres(numero, carnet_isole, capsys):
    ajouter(capsys, *TEXTES)
    assert main(["supprimer", str(numero)]) == 0
    capture = capsys.readouterr()
    assert capture.out == f"Note {numero} supprimée.\n"
    assert capture.err == ""
    restants = TEXTES[: numero - 1] + TEXTES[numero:]
    assert textes_du_carnet(carnet_isole) == restants
    assert carnet_isole.read_bytes() == contenu_attendu(restants)


def test_supprimer_commande_installee(carnet_isole):
    for texte in TEXTES:
        assert carnet("ajouter", texte).returncode == 0
    resultat = carnet("supprimer", "3")
    assert resultat.returncode == 0
    assert resultat.stdout == "Note 3 supprimée.\n".encode("utf-8")
    assert resultat.stderr == b""
    assert carnet_isole.read_bytes() == contenu_attendu(TEXTES[:2])


def test_supprimer_la_seule_note_laisse_un_carnet_vide(carnet_isole, capsys):
    ajouter(capsys, "seule")
    assert main(["supprimer", "1"]) == 0
    assert capsys.readouterr().out == "Note 1 supprimée.\n"
    assert carnet_isole.read_bytes() == b"[]\n"
    assert main(["lister"]) == 0
    assert capsys.readouterr().out == ""


def test_supprimer_numero_avec_zeros_en_tete(carnet_isole, capsys):
    ajouter(capsys, "a", "b")
    assert main(["supprimer", "02"]) == 0
    assert capsys.readouterr().out == "Note 2 supprimée.\n"
    assert textes_du_carnet(carnet_isole) == ["a"]


def test_delete_note_renvoie_le_texte_supprime(carnet_isole):
    for texte in TEXTES:
        storage.add_note(texte)
    assert storage.delete_note(1) == TEXTES[0]
    assert storage.load_notes() == TEXTES[1:]


# --- Critère 3 : numéros recalculés après suppression ---------------------------


def test_numeros_recalcules_apres_supprimer_2(capsys):
    ajouter(capsys, *TEXTES)
    assert main(["supprimer", "2"]) == 0
    capsys.readouterr()
    assert main(["lister"]) == 0
    assert capsys.readouterr().out == f"1. {TEXTES[0]}\n2. {TEXTES[2]}\n"


def test_numeros_recalcules_commande_installee():
    for texte in ("un", "deux", "trois"):
        assert carnet("ajouter", texte).returncode == 0
    assert carnet("supprimer", "2").returncode == 0
    resultat = carnet("lister")
    assert resultat.returncode == 0
    assert resultat.stdout == b"1. un\n2. trois\n"


def test_suppressions_successives(carnet_isole, capsys):
    ajouter(capsys, "a", "b", "c", "d")
    for numero in ("1", "1", "2"):
        assert main(["supprimer", numero]) == 0
    capsys.readouterr()
    assert textes_du_carnet(carnet_isole) == ["c"]


# --- Critère 4 : numéro hors bornes ---------------------------------------------


@pytest.mark.parametrize("numero", ["0", "4", "99"])
def test_numero_inexistant_code_1_carnet_intact(numero, carnet_isole, capsys):
    ajouter(capsys, *TEXTES)
    avant = carnet_isole.read_bytes()
    assert main(["supprimer", numero]) == 1
    capture = capsys.readouterr()
    assert capture.out == ""
    assert capture.err == (
        f"carnet : erreur : aucune note numéro {numero} : le carnet contient 3 notes, "
        "numérotées de 1 à 3 ; rien n'a été modifié\n"
    )
    assert carnet_isole.read_bytes() == avant


@pytest.mark.parametrize("numero", ["0", "1", "2"])
def test_numero_sur_carnet_absent_ne_cree_rien(numero, carnet_isole, tmp_path, capsys):
    assert main(["supprimer", numero]) == 1
    capture = capsys.readouterr()
    assert capture.out == ""
    assert f"aucune note numéro {numero}" in capture.err
    assert "le carnet est vide" in capture.err
    assert not carnet_isole.exists()
    assert not chemin_verrou(carnet_isole).exists()


def test_carnet_absent_dossier_parent_non_cree(monkeypatch, tmp_path):
    fichier = tmp_path / "nouveau" / "dossier" / "notes.json"
    monkeypatch.setenv("CARNET_FICHIER", str(fichier))
    resultat = carnet("supprimer", "1")
    assert resultat.returncode == 1
    assert resultat.stdout == b""
    assert "aucune note numéro 1" in resultat.stderr.decode("utf-8")
    assert not (tmp_path / "nouveau").exists()


def test_numero_sur_carnet_vide_existant(carnet_isole, capsys):
    carnet_isole.write_bytes(b"[]")
    assert main(["supprimer", "1"]) == 1
    assert "le carnet est vide" in capsys.readouterr().err
    assert carnet_isole.read_bytes() == b"[]"


def test_numero_hors_bornes_carnet_d_une_note(carnet_isole, capsys):
    ajouter(capsys, "seule")
    assert main(["supprimer", "2"]) == 1
    assert "le carnet contient 1 note ;" in capsys.readouterr().err


def test_numero_inexistant_commande_installee(carnet_isole):
    for texte in ("un", "deux"):
        assert carnet("ajouter", texte).returncode == 0
    avant = carnet_isole.read_bytes()
    resultat = carnet("supprimer", "3")
    assert resultat.returncode == 1
    assert resultat.stdout == b""
    erreur = resultat.stderr.decode("utf-8")
    assert erreur.startswith("carnet : erreur : aucune note numéro 3")
    assert carnet_isole.read_bytes() == avant


def test_numero_devenu_inexistant_sous_verrou(carnet_isole, monkeypatch):
    """Le numéro est revérifié sous verrou : rien n'est écrit s'il a disparu entre-temps."""
    storage.add_note("a")
    storage.add_note("b")
    avant = carnet_isole.read_bytes()
    lectures = iter([["a", "b"], ["a"]])
    monkeypatch.setattr(storage, "load_notes", lambda: next(lectures))
    with pytest.raises(storage.NoteNotFoundError):
        storage.delete_note(2)
    assert carnet_isole.read_bytes() == avant


# --- Critère 5 : usage incorrect ------------------------------------------------


@pytest.mark.parametrize(
    "arguments",
    [[], ["abc"], ["1.5"], ["-1"], ["+1"], [" 1"], ["1e2"], ["١"], [""], ["--", "-1"]],
)
def test_usage_incorrect_code_2_carnet_intact(arguments, carnet_isole, capsys):
    ajouter(capsys, *TEXTES)
    avant = carnet_isole.read_bytes()
    with pytest.raises(SystemExit) as sortie:
        main(["supprimer", *arguments])
    assert sortie.value.code == 2
    capture = capsys.readouterr()
    assert capture.out == ""
    assert "usage: carnet supprimer" in capture.err
    assert carnet_isole.read_bytes() == avant


def test_trop_d_arguments_code_2_carnet_intact(carnet_isole, capsys):
    ajouter(capsys, *TEXTES)
    avant = carnet_isole.read_bytes()
    with pytest.raises(SystemExit) as sortie:
        main(["supprimer", "1", "2"])
    assert sortie.value.code == 2
    capture = capsys.readouterr()
    assert capture.out == ""
    assert "usage: carnet" in capture.err
    assert "unrecognized arguments: 2" in capture.err
    assert carnet_isole.read_bytes() == avant


@pytest.mark.parametrize("valeur", ["abc", "1.5", "-1"])
def test_usage_incorrect_message_cite_la_valeur(valeur, capsys):
    with pytest.raises(SystemExit):
        main(["supprimer", valeur])
    assert f"numéro de note invalide : « {valeur} »" in capsys.readouterr().err


@pytest.mark.parametrize("arguments", [[], ["abc"], ["1.5"], ["-1"]])
def test_usage_incorrect_commande_installee(arguments, carnet_isole):
    assert carnet("ajouter", "garde").returncode == 0
    avant = carnet_isole.read_bytes()
    resultat = carnet("supprimer", *arguments)
    assert resultat.returncode == 2
    assert resultat.stdout == b""
    assert b"usage: carnet supprimer" in resultat.stderr
    assert carnet_isole.read_bytes() == avant


def test_usage_incorrect_sur_carnet_absent_ne_cree_rien(carnet_isole):
    resultat = carnet("supprimer", "-1")
    assert resultat.returncode == 2
    assert not carnet_isole.exists()
    assert not chemin_verrou(carnet_isole).exists()


# --- Critère 6 : carnet invalide et verrou --------------------------------------


@pytest.mark.parametrize(
    "contenu", [b"{pas du json", b'{"texte": "x"}', b"\xff\xfe", b'[{"texte": 1}]']
)
def test_carnet_invalide_code_1_fichier_intact(contenu, carnet_isole):
    carnet_isole.write_bytes(contenu)
    resultat = carnet("supprimer", "1")
    assert resultat.returncode == 1
    assert resultat.stdout == b""
    erreur = resultat.stderr.decode("utf-8")
    assert erreur.startswith("carnet : erreur : le carnet")
    assert str(carnet_isole) in erreur
    assert carnet_isole.read_bytes() == contenu


def test_carnet_illisible_code_1(carnet_isole, capsys):
    carnet_isole.mkdir()
    assert main(["supprimer", "1"]) == 1
    capture = capsys.readouterr()
    assert capture.out == ""
    assert "impossible de lire le carnet" in capture.err
    assert carnet_isole.is_dir()


def test_supprimer_passe_par_update_notes(carnet_isole, monkeypatch, capsys):
    ajouter(capsys, "a", "b")
    appels = []
    original = storage.update_notes

    def espion(transform):
        appels.append(transform)
        return original(transform)

    monkeypatch.setattr(storage, "update_notes", espion)
    assert main(["supprimer", "1"]) == 0
    assert len(appels) == 1
    assert textes_du_carnet(carnet_isole) == ["b"]


def test_supprimer_attend_le_verrou(carnet_isole):
    """Un verrou tenu fait attendre `supprimer`, qui aboutit une fois le verrou relâché."""
    for texte in ("a", "b", "c"):
        assert carnet("ajouter", texte).returncode == 0
    verrou = chemin_verrou(carnet_isole)
    with verrou.open("a") as flux:
        fcntl.flock(flux.fileno(), fcntl.LOCK_EX)
        processus = subprocess.Popen(
            [commande_carnet(), "supprimer", "2"],
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
        )
        try:
            time.sleep(1.0)
            assert processus.poll() is None, "supprimer n'a pas attendu le verrou"
            assert textes_du_carnet(carnet_isole) == ["a", "b", "c"]
        finally:
            fcntl.flock(flux.fileno(), fcntl.LOCK_UN)
        sortie, erreur = processus.communicate(timeout=DELAI_SOUS_PROCESSUS)
    assert processus.returncode == 0, erreur
    assert sortie == "Note 2 supprimée.\n".encode("utf-8")
    assert textes_du_carnet(carnet_isole) == ["a", "c"]


def test_verrou_jamais_libere_code_1_carnet_intact(carnet_isole, monkeypatch, capsys):
    ajouter(capsys, "a", "b")
    avant = carnet_isole.read_bytes()
    monkeypatch.setattr(storage, "LOCK_TIMEOUT", 0.2)
    with chemin_verrou(carnet_isole).open("a") as flux:
        fcntl.flock(flux.fileno(), fcntl.LOCK_EX)
        assert main(["supprimer", "1"]) == 1
    capture = capsys.readouterr()
    assert capture.out == ""
    assert "occupé par une autre commande" in capture.err
    assert carnet_isole.read_bytes() == avant


def test_ajout_et_suppression_simultanes_ne_perdent_rien(carnet_isole):
    for texte in ("a", "b"):
        assert carnet("ajouter", texte).returncode == 0
    verrou = chemin_verrou(carnet_isole)
    with verrou.open("a") as flux:
        fcntl.flock(flux.fileno(), fcntl.LOCK_EX)
        processus = [
            subprocess.Popen([commande_carnet(), *arguments], stdout=subprocess.PIPE)
            for arguments in (["supprimer", "1"], ["ajouter", "c"], ["ajouter", "d"])
        ]
        time.sleep(0.5)
        fcntl.flock(flux.fileno(), fcntl.LOCK_UN)
    for p in processus:
        p.communicate(timeout=DELAI_SOUS_PROCESSUS)
        assert p.returncode == 0
    restants = textes_du_carnet(carnet_isole)
    assert "a" not in restants
    assert sorted(restants) == ["b", "c", "d"]
