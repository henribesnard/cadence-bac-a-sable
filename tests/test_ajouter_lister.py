"""Tests de bout en bout des sous-commandes `ajouter` et `lister`."""

import json
import os
import shutil
import subprocess
import sys

import pytest

from carnet.cli import main

TEXTE_PIEGE = "  Café — 1er essai\nligne 2  "


def carnet(*arguments, env=None):
    """Lance la commande installée `carnet` et renvoie le résultat en octets."""
    chemin = shutil.which("carnet")
    assert chemin is not None, "la commande `carnet` n'est pas installée (pip install -e .)"
    return subprocess.run(
        [chemin, *arguments], capture_output=True, timeout=60, env=env
    )


# --- Critère 1 : relecture octet pour octet -----------------------------------


def test_ajouter_puis_lister_octet_pour_octet():
    ajout = carnet("ajouter", TEXTE_PIEGE)
    assert ajout.returncode == 0
    assert ajout.stdout == "Note ajoutée.\n".encode("utf-8")
    assert ajout.stderr == b""
    lecture = carnet("lister")
    assert lecture.returncode == 0
    assert lecture.stdout == ("1. " + TEXTE_PIEGE + "\n").encode("utf-8")
    assert lecture.stdout.removeprefix(b"1. ") == (TEXTE_PIEGE + "\n").encode("utf-8")
    assert lecture.stderr == b""


def test_relecture_octet_pour_octet_avec_locale_c():
    env = {**os.environ, "LC_ALL": "C", "LANG": "C"}
    env.pop("PYTHONIOENCODING", None)
    assert carnet("ajouter", TEXTE_PIEGE, env=env).returncode == 0
    lecture = carnet("lister", env=env)
    assert lecture.stdout == ("1. " + TEXTE_PIEGE + "\n").encode("utf-8")


def test_module_python_ajouter_lister():
    for texte in ("un", "deux"):
        resultat = subprocess.run(
            [sys.executable, "-m", "carnet", "ajouter", texte],
            capture_output=True,
            timeout=60,
        )
        assert resultat.returncode == 0
    resultat = subprocess.run(
        [sys.executable, "-m", "carnet", "lister"], capture_output=True, timeout=60
    )
    assert resultat.stdout == b"1. un\n2. deux\n"


@pytest.mark.parametrize(
    "texte",
    [TEXTE_PIEGE, "x", " a ", "ligne 1\n\nligne 3", "émoji 😀 et \t tabulation", "-- tiret"],
)
def test_main_ajouter_lister_identique(texte, capsys):
    assert main(["ajouter", texte]) == 0
    assert capsys.readouterr().out == "Note ajoutée.\n"
    assert main(["lister"]) == 0
    capture = capsys.readouterr()
    assert capture.out == "1. " + texte + "\n"
    assert capture.out.removeprefix("1. ") == texte + "\n"
    assert capture.err == ""


# --- Critère 2 : ordre de saisie, carnet vide ---------------------------------


def test_lister_dans_l_ordre_de_saisie(capsys):
    textes = ["premier", "deuxième", "troisième\nsur deux lignes"]
    for texte in textes:
        assert main(["ajouter", texte]) == 0
    capsys.readouterr()
    assert main(["lister"]) == 0
    assert capsys.readouterr().out == "".join(
        f"{numero}. {texte}\n" for numero, texte in enumerate(textes, start=1)
    )


def test_lister_carnet_vide_main(capsys, carnet_isole):
    assert main(["lister"]) == 0
    capture = capsys.readouterr()
    assert capture.out == ""
    assert capture.err == ""
    assert not carnet_isole.exists()


def test_lister_carnet_vide_commande():
    resultat = carnet("lister")
    assert resultat.returncode == 0
    assert resultat.stdout == b""
    assert resultat.stderr == b""


def test_lister_liste_vide_existante(carnet_isole, capsys):
    carnet_isole.write_text("[]", encoding="utf-8")
    assert main(["lister"]) == 0
    assert capsys.readouterr().out == ""


def test_lister_numerote_exemple_du_critere(capsys):
    """Session 09, critère 1 : notes `a` puis `b\\nc` → `1. a\\n2. b\\nc\\n`."""
    assert main(["ajouter", "a"]) == 0
    assert main(["ajouter", "b\nc"]) == 0
    capsys.readouterr()
    assert main(["lister"]) == 0
    capture = capsys.readouterr()
    assert capture.out == "1. a\n2. b\nc\n"
    assert capture.err == ""


def test_lister_numerote_commande():
    for texte in ("a", "b\nc", "  d  "):
        assert carnet("ajouter", texte).returncode == 0
    resultat = carnet("lister")
    assert resultat.returncode == 0
    assert resultat.stdout == "1. a\n2. b\nc\n3.   d  \n".encode("utf-8")
    assert resultat.stderr == b""


def test_lister_numeros_a_plusieurs_chiffres(capsys):
    textes = [f"n{i}" for i in range(1, 13)]
    for texte in textes:
        assert main(["ajouter", texte]) == 0
    capsys.readouterr()
    assert main(["lister"]) == 0
    lignes = capsys.readouterr().out.splitlines()
    assert lignes[0] == "1. n1"
    assert lignes[9] == "10. n10"
    assert lignes[11] == "12. n12"


# --- Critère 3 : emplacement --------------------------------------------------


def test_commande_ecrit_dans_carnet_fichier(carnet_isole):
    assert carnet("ajouter", "ici").returncode == 0
    assert json.loads(carnet_isole.read_text(encoding="utf-8")) == [{"texte": "ici"}]


def test_commande_xdg_data_home(tmp_path):
    env = {k: v for k, v in os.environ.items() if k != "CARNET_FICHIER"}
    assert carnet("ajouter", "xdg", env=env).returncode == 0
    assert (tmp_path / "xdg-data" / "carnet" / "notes.json").is_file()
    assert carnet("lister", env=env).stdout == b"1. xdg\n"


def test_commande_emplacement_par_defaut(tmp_path):
    env = {
        k: v
        for k, v in os.environ.items()
        if k not in ("CARNET_FICHIER", "XDG_DATA_HOME")
    }
    assert carnet("ajouter", "maison", env=env).returncode == 0
    fichier = tmp_path / "home" / ".local" / "share" / "carnet" / "notes.json"
    assert json.loads(fichier.read_text(encoding="utf-8")) == [{"texte": "maison"}]
    assert carnet("lister", env=env).stdout == b"1. maison\n"


def test_commande_cree_le_dossier_parent(monkeypatch, tmp_path):
    fichier = tmp_path / "nouveau" / "dossier" / "notes.json"
    monkeypatch.setenv("CARNET_FICHIER", str(fichier))
    assert carnet("ajouter", "x").returncode == 0
    assert fichier.is_file()


# --- Critère 4 : JSON UTF-8, fichier absent -----------------------------------


def test_commande_stocke_du_json_utf8(carnet_isole):
    assert carnet("ajouter", TEXTE_PIEGE).returncode == 0
    brut = carnet_isole.read_bytes()
    assert "Café —".encode("utf-8") in brut
    assert json.loads(brut.decode("utf-8")) == [{"texte": TEXTE_PIEGE}]


def test_ajouter_avec_fichier_absent_cree_le_carnet(carnet_isole):
    assert not carnet_isole.exists()
    assert main(["ajouter", "première"]) == 0
    assert json.loads(carnet_isole.read_text(encoding="utf-8")) == [{"texte": "première"}]


# --- Critère 5 : fichier invalide ---------------------------------------------


@pytest.mark.parametrize("arguments", [["lister"], ["ajouter", "nouvelle"]])
@pytest.mark.parametrize("contenu", [b"{pas du json", b'{"texte": "x"}', b"\xff\xfe"])
def test_fichier_invalide_code_1_et_fichier_intact(carnet_isole, arguments, contenu):
    carnet_isole.write_bytes(contenu)
    resultat = carnet(*arguments)
    assert resultat.returncode == 1
    assert resultat.stdout == b""
    erreur = resultat.stderr.decode("utf-8")
    assert erreur.startswith("carnet : erreur : le carnet")
    assert str(carnet_isole) in erreur
    assert carnet_isole.read_bytes() == contenu


@pytest.mark.parametrize("arguments", [["lister"], ["ajouter", "nouvelle"]])
def test_fichier_illisible_code_1(carnet_isole, arguments, capsys):
    carnet_isole.mkdir()
    assert main(arguments) == 1
    capture = capsys.readouterr()
    assert capture.out == ""
    assert "impossible de lire le carnet" in capture.err
    assert carnet_isole.is_dir()


# --- Critère 6 : usage incorrect ----------------------------------------------


def test_ajouter_sans_argument_main(capsys, carnet_isole):
    with pytest.raises(SystemExit) as sortie:
        main(["ajouter"])
    assert sortie.value.code == 2
    assert "usage: carnet ajouter" in capsys.readouterr().err
    assert not carnet_isole.exists()


def test_ajouter_sans_argument_commande(carnet_isole):
    resultat = carnet("ajouter")
    assert resultat.returncode == 2
    assert resultat.stdout == b""
    assert b"usage: carnet ajouter" in resultat.stderr
    assert not carnet_isole.exists()


@pytest.mark.parametrize("texte", ["", " ", "   ", "\n", " \t\n ", "  "])
def test_ajouter_texte_vide_ou_blanc_refuse(texte, capsys, carnet_isole):
    assert main(["ajouter", texte]) == 2
    capture = capsys.readouterr()
    assert capture.out == ""
    assert "le texte de la note ne peut pas être vide" in capture.err
    assert not carnet_isole.exists()


def test_texte_blanc_refuse_n_ajoute_rien_a_un_carnet_existant(carnet_isole, capsys):
    assert main(["ajouter", "garde"]) == 0
    original = carnet_isole.read_bytes()
    assert main(["ajouter", "  "]) == 2
    assert carnet_isole.read_bytes() == original
    capsys.readouterr()
    assert main(["lister"]) == 0
    assert capsys.readouterr().out == "1. garde\n"


@pytest.mark.parametrize("texte", ["", "   "])
def test_ajouter_texte_vide_commande(texte, carnet_isole):
    resultat = carnet("ajouter", texte)
    assert resultat.returncode == 2
    assert resultat.stdout == b""
    assert "ne peut pas être vide" in resultat.stderr.decode("utf-8")
    assert not carnet_isole.exists()


def test_ajouter_trop_d_arguments(carnet_isole):
    resultat = carnet("ajouter", "un", "deux")
    assert resultat.returncode == 2
    assert not carnet_isole.exists()
