"""Tests du module `carnet.storage` : emplacement, format, lecture et écriture."""

import json
import os
from pathlib import Path

import pytest

from carnet import storage
from carnet.storage import StorageError, add_note, load_notes, notes_path


# --- Emplacement (critère 3) --------------------------------------------------


def test_emplacement_carnet_fichier(carnet_isole):
    assert notes_path() == carnet_isole


def test_emplacement_xdg_data_home(monkeypatch, tmp_path):
    monkeypatch.delenv("CARNET_FICHIER")
    assert notes_path() == tmp_path / "xdg-data" / "carnet" / "notes.json"


def test_emplacement_par_defaut_sous_home(monkeypatch, tmp_path):
    monkeypatch.delenv("CARNET_FICHIER")
    monkeypatch.delenv("XDG_DATA_HOME")
    attendu = tmp_path / "home" / ".local" / "share" / "carnet" / "notes.json"
    assert notes_path() == attendu


@pytest.mark.parametrize("variable", ["CARNET_FICHIER", "XDG_DATA_HOME"])
def test_variable_vide_ignoree(monkeypatch, tmp_path, variable):
    monkeypatch.setenv("CARNET_FICHIER", "")
    if variable == "XDG_DATA_HOME":
        monkeypatch.setenv("XDG_DATA_HOME", "")
        attendu = tmp_path / "home" / ".local" / "share" / "carnet" / "notes.json"
    else:
        attendu = tmp_path / "xdg-data" / "carnet" / "notes.json"
    assert notes_path() == attendu


def test_dossier_parent_cree(monkeypatch, tmp_path):
    fichier = tmp_path / "a" / "b" / "notes.json"
    monkeypatch.setenv("CARNET_FICHIER", str(fichier))
    add_note("bonjour")
    assert fichier.is_file()


def test_ecriture_a_l_emplacement_xdg(monkeypatch, tmp_path):
    monkeypatch.delenv("CARNET_FICHIER")
    add_note("xdg")
    fichier = tmp_path / "xdg-data" / "carnet" / "notes.json"
    assert json.loads(fichier.read_text(encoding="utf-8")) == [{"texte": "xdg"}]
    assert not (tmp_path / "home").exists()


def test_ecriture_a_l_emplacement_par_defaut(monkeypatch, tmp_path):
    monkeypatch.delenv("CARNET_FICHIER")
    monkeypatch.delenv("XDG_DATA_HOME")
    add_note("défaut")
    fichier = tmp_path / "home" / ".local" / "share" / "carnet" / "notes.json"
    assert load_notes() == ["défaut"]
    assert fichier.is_file()


# --- Format (critère 4) -------------------------------------------------------


def test_fichier_absent_vaut_carnet_vide(carnet_isole):
    assert not carnet_isole.exists()
    assert load_notes() == []
    assert not carnet_isole.exists()


def test_format_json_utf8(carnet_isole):
    add_note("Café — 1er")
    add_note("deux")
    brut = carnet_isole.read_bytes()
    assert "Café — 1er".encode("utf-8") in brut  # écrit tel quel, pas en \\u
    assert json.loads(brut.decode("utf-8")) == [{"texte": "Café — 1er"}, {"texte": "deux"}]


def test_relecture_identique_et_ordre(carnet_isole):
    textes = ["  Café — 1er essai\nligne 2  ", "b", "\ttab\r\n", "😀"]
    for texte in textes:
        add_note(texte)
    assert load_notes() == textes


def test_lecture_d_un_fichier_ecrit_a_la_main(carnet_isole):
    carnet_isole.write_text('[{"texte": "à la main"}]', encoding="utf-8")
    assert load_notes() == ["à la main"]


def test_aucun_fichier_temporaire_restant(carnet_isole):
    add_note("x")
    # Session 08 : le fichier de verrou `.notes.json.lock` reste, par conception.
    assert sorted(p.name for p in carnet_isole.parent.iterdir()) == [
        f".{carnet_isole.name}.lock",
        carnet_isole.name,
    ]


# --- Fichier invalide (critère 5) ---------------------------------------------

CONTENUS_INVALIDES = [
    b"",
    b"pas du json",
    b'[{"texte": "x"',
    b'{"texte": "x"}',
    b'["x"]',
    b'[{"texte": 3}]',
    b'[{"autre": "x"}]',
    b"\xff\xfe\x00",
]


@pytest.mark.parametrize("contenu", CONTENUS_INVALIDES)
def test_contenu_invalide_leve_storage_error(carnet_isole, contenu):
    carnet_isole.write_bytes(contenu)
    with pytest.raises(StorageError) as erreur:
        load_notes()
    assert str(carnet_isole) in str(erreur.value)
    assert carnet_isole.read_bytes() == contenu


@pytest.mark.parametrize("contenu", CONTENUS_INVALIDES)
def test_ajout_refuse_si_contenu_invalide(carnet_isole, contenu):
    carnet_isole.write_bytes(contenu)
    with pytest.raises(StorageError):
        add_note("nouvelle")
    assert carnet_isole.read_bytes() == contenu


def test_fichier_illisible_dossier(carnet_isole):
    carnet_isole.mkdir()
    with pytest.raises(StorageError, match="impossible de lire"):
        load_notes()
    assert carnet_isole.is_dir()


@pytest.mark.skipif(
    not hasattr(os, "geteuid") or os.geteuid() == 0,
    reason="les droits de fichier ne s'appliquent pas à root",
)
def test_fichier_illisible_droits(carnet_isole):
    carnet_isole.write_bytes(b'[{"texte": "secret"}]')
    carnet_isole.chmod(0)
    try:
        with pytest.raises(StorageError, match="impossible de lire"):
            load_notes()
        with pytest.raises(StorageError):
            add_note("x")
    finally:
        carnet_isole.chmod(0o600)
    assert carnet_isole.read_bytes() == b'[{"texte": "secret"}]'


def test_fichier_illisible_simule(carnet_isole, monkeypatch):
    """Même cas que les droits, indépendamment de l'utilisateur qui lance les tests."""
    carnet_isole.write_bytes(b"[]")

    def refuse(self):
        raise PermissionError(13, "Permission non accordée")

    monkeypatch.setattr(Path, "read_bytes", refuse)
    with pytest.raises(StorageError, match="impossible de lire"):
        load_notes()


def test_echec_d_ecriture_laisse_le_fichier_intact(carnet_isole, monkeypatch):
    add_note("avant")
    original = carnet_isole.read_bytes()

    def echoue(source, destination):
        raise OSError(28, "Plus de place")

    monkeypatch.setattr(storage.os, "replace", echoue)
    with pytest.raises(StorageError, match="impossible d'écrire"):
        add_note("après")
    assert carnet_isole.read_bytes() == original
    # Session 08 : le fichier de verrou `.notes.json.lock` reste, par conception.
    assert sorted(p.name for p in carnet_isole.parent.iterdir()) == [
        f".{carnet_isole.name}.lock",
        carnet_isole.name,
    ]


def test_texte_non_encodable(carnet_isole):
    with pytest.raises(StorageError):
        add_note("\udcff")
    assert not carnet_isole.exists()
