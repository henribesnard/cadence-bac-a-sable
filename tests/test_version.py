"""Tests du socle : version, aide, usage incorrect et API du module `carnet.cli`."""

import argparse
import shutil
import subprocess
import sys
import tomllib
from importlib.metadata import version
from pathlib import Path

import pytest

from carnet.cli import build_parser, main

RACINE = Path(__file__).resolve().parent.parent
VERSION_ATTENDUE = "0.2.0"
SORTIE_VERSION = f"carnet {VERSION_ATTENDUE}\n"


def lancer(*arguments):
    return subprocess.run(list(arguments), capture_output=True, text=True, timeout=60)


def commande_carnet():
    chemin = shutil.which("carnet")
    assert chemin is not None, "la commande `carnet` n'est pas installée (pip install -e .)"
    return chemin


# --- Version -----------------------------------------------------------------


def test_commande_carnet_version():
    resultat = lancer(commande_carnet(), "--version")
    assert resultat.returncode == 0
    assert resultat.stdout == SORTIE_VERSION


def test_module_carnet_version():
    resultat = lancer(sys.executable, "-m", "carnet", "--version")
    assert resultat.returncode == 0
    assert resultat.stdout == SORTIE_VERSION


def test_main_version(capsys):
    with pytest.raises(SystemExit) as sortie:
        main(["--version"])
    assert sortie.value.code == 0
    assert capsys.readouterr().out == SORTIE_VERSION


def test_version_ecrite_une_seule_fois_dans_pyproject():
    with (RACINE / "pyproject.toml").open("rb") as flux:
        projet = tomllib.load(flux)["project"]
    assert projet["version"] == VERSION_ATTENDUE
    assert version("carnet") == VERSION_ATTENDUE
    for source in (RACINE / "src" / "carnet").rglob("*.py"):
        assert VERSION_ATTENDUE not in source.read_text(encoding="utf-8"), source
    cli = (RACINE / "src" / "carnet" / "cli.py").read_text(encoding="utf-8")
    assert "importlib.metadata" in cli


# --- Aide et usage incorrect -------------------------------------------------


def test_main_aide(capsys):
    with pytest.raises(SystemExit) as sortie:
        main(["--help"])
    assert sortie.value.code == 0
    assert "usage: carnet" in capsys.readouterr().out


def test_commande_carnet_aide():
    resultat = lancer(commande_carnet(), "--help")
    assert resultat.returncode == 0
    assert "--version" in resultat.stdout


@pytest.mark.parametrize("arguments", [[], ["inconnue"]])
def test_main_usage_incorrect(arguments, capsys):
    with pytest.raises(SystemExit) as sortie:
        main(arguments)
    assert sortie.value.code == 2
    capture = capsys.readouterr()
    assert capture.out == ""
    assert "usage: carnet" in capture.err


@pytest.mark.parametrize("arguments", [[], ["inconnue"]])
def test_commande_carnet_usage_incorrect(arguments):
    resultat = lancer(commande_carnet(), *arguments)
    assert resultat.returncode == 2
    assert resultat.stdout == ""
    assert "usage: carnet" in resultat.stderr


# --- API du module ------------------------------------------------------------


def test_build_parser_renvoie_un_analyseur_argparse():
    analyseur = build_parser()
    assert isinstance(analyseur, argparse.ArgumentParser)
    assert analyseur.prog == "carnet"


def test_main_renvoie_un_code_entier_quand_une_commande_aboutit(monkeypatch):
    """`main` renvoie l'entier produit par la fonction associée à la sous-commande."""
    analyseur = build_parser()
    sous_parseurs = next(
        action
        for action in analyseur._actions
        if isinstance(action, argparse._SubParsersAction)
    )
    essai = sous_parseurs.add_parser("essai")
    essai.set_defaults(func=lambda args: 0)
    monkeypatch.setattr("carnet.cli.build_parser", lambda: analyseur)
    code = main(["essai"])
    assert isinstance(code, int)
    assert code == 0


def test_isolation_du_carnet(carnet_isole, tmp_path):
    import os

    assert os.environ["CARNET_FICHIER"] == str(carnet_isole)
    assert Path(os.environ["CARNET_FICHIER"]).is_relative_to(tmp_path)
