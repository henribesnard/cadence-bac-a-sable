"""Tests de la recherche des notes : `search_notes` et `carnet chercher`.

Les notes des tests de bout en bout sont toujours créées avec `carnet ajouter`.
"""

import re
import shutil
import subprocess
import sys

import pytest

from carnet.cli import main
from carnet.search import search_notes


def carnet(*arguments):
    """Lance la commande installée `carnet` et renvoie le résultat en octets."""
    chemin = shutil.which("carnet")
    assert chemin is not None, "la commande `carnet` n'est pas installée (pip install -e .)"
    return subprocess.run([chemin, *arguments], capture_output=True, timeout=60)


def ajouter(*textes):
    """Ajoute des notes par la commande `carnet ajouter`, comme un utilisateur."""
    for texte in textes:
        resultat = carnet("ajouter", texte)
        assert resultat.returncode == 0, resultat.stderr


def ajouter_main(capsys, *textes):
    """Ajoute des notes par `main(["ajouter", ...])` et vide la capture."""
    for texte in textes:
        assert main(["ajouter", texte]) == 0
    capsys.readouterr()


# --- Fonction pure search_notes -----------------------------------------------


def test_search_notes_sous_chaine_et_ordre():
    notes = ["le chat dort", "un chien", "chatons", "rien"]
    assert search_notes(notes, "chat") == ["le chat dort", "chatons"]


def test_search_notes_casefold_des_deux_cotes():
    notes = ["un café", "UN CAFÉ", "Straße", "autre"]
    assert search_notes(notes, "CAFÉ") == ["un café", "UN CAFÉ"]
    assert search_notes(notes, "café") == ["un café", "UN CAFÉ"]
    # casefold (et non lower) : « ß » se replie en « ss ».
    assert search_notes(notes, "STRASSE") == ["Straße"]


def test_search_notes_sans_normalisation_des_accents():
    assert search_notes(["un café"], "cafe") == []


def test_search_notes_ne_modifie_pas_la_liste_et_rend_les_notes_telles_quelles():
    notes = ["  Note A  ", "note b"]
    copie = list(notes)
    assert search_notes(notes, "NOTE") == ["  Note A  ", "note b"]
    assert notes == copie


def test_search_notes_aucun_resultat_ou_liste_vide():
    assert search_notes(["un", "deux"], "trois") == []
    assert search_notes([], "x") == []


# --- Critère 1 : notes contenant le terme, ordre de saisie, format de lister --


def test_chercher_affiche_exactement_les_notes_trouvees():
    ajouter("acheter du pain", "appeler Marie", "pain au chocolat", "rien à voir")
    resultat = carnet("chercher", "pain")
    assert resultat.returncode == 0
    assert resultat.stdout == "acheter du pain\npain au chocolat\n".encode("utf-8")
    assert resultat.stderr == b""


def test_chercher_meme_format_que_lister():
    textes = ["  première note — multi\nligne  ", "seconde note", "troisième note\t"]
    ajouter(*textes)
    lister = carnet("lister")
    chercher = carnet("chercher", "note")
    assert chercher.returncode == 0
    # Session 09 : `lister` numérote ses notes, `chercher` garde les textes seuls
    # (hypothèse Q15). On compare à `lister` privée de ses préfixes `N. `.
    attendu = "".join(t + "\n" for t in textes).encode("utf-8")
    assert chercher.stdout == attendu
    sortie_lister = lister.stdout.decode("utf-8")
    for numero in range(1, len(textes) + 1):
        prefixe = f"{numero}. "
        assert sortie_lister.startswith(prefixe)
        sortie_lister = sortie_lister[len(prefixe) :]
        texte = textes[numero - 1] + "\n"
        assert sortie_lister.startswith(texte)
        sortie_lister = sortie_lister[len(texte) :]
    assert sortie_lister == ""
    assert not re.match(rb"\d+\. ", chercher.stdout)


def test_chercher_sous_chaine_au_milieu_d_un_mot(capsys):
    ajouter_main(capsys, "inattendu", "attente", "autre")
    assert main(["chercher", "tten"]) == 0
    capture = capsys.readouterr()
    assert capture.out == "inattendu\nattente\n"
    assert capture.err == ""


def test_chercher_terme_avec_espaces_interieurs(capsys):
    ajouter_main(capsys, "un café noir", "café", "un  café")
    assert main(["chercher", "un café"]) == 0
    assert capsys.readouterr().out == "un café noir\n"


def test_chercher_par_module_python():
    ajouter("alpha", "beta", "alphabet")
    resultat = subprocess.run(
        [sys.executable, "-m", "carnet", "chercher", "alpha"],
        capture_output=True,
        timeout=60,
    )
    assert resultat.returncode == 0
    assert resultat.stdout == b"alpha\nalphabet\n"


# --- Critère 2 : casse ignorée par casefold, accents non normalisés -----------


def test_chercher_majuscules_trouve_un_cafe():
    ajouter("un café", "un thé")
    resultat = carnet("chercher", "CAFÉ")
    assert resultat.returncode == 0
    assert resultat.stdout == "un café\n".encode("utf-8")


def test_chercher_sans_accent_ne_trouve_pas_un_cafe():
    ajouter("un café", "un thé")
    resultat = carnet("chercher", "cafe")
    assert resultat.returncode == 0
    assert resultat.stdout == b""


def test_chercher_casefold_eszett(capsys):
    ajouter_main(capsys, "Große Straße", "rue")
    assert main(["chercher", "STRASSE"]) == 0
    assert capsys.readouterr().out == "Große Straße\n"


# --- Critère 3 : aucun résultat ou carnet vide --------------------------------


def test_chercher_aucune_note_trouvee():
    ajouter("un", "deux")
    resultat = carnet("chercher", "trois")
    assert resultat.returncode == 0
    assert resultat.stdout == b""
    assert resultat.stderr == b""


def test_chercher_carnet_vide_fichier_absent(carnet_isole):
    resultat = carnet("chercher", "quoi")
    assert resultat.returncode == 0
    assert resultat.stdout == b""
    assert resultat.stderr == b""
    assert not carnet_isole.exists()


def test_chercher_carnet_vide_main(capsys):
    assert main(["chercher", "quoi"]) == 0
    capture = capsys.readouterr()
    assert capture.out == ""
    assert capture.err == ""


# --- Critère 4 : terme absent, vide ou blanc ----------------------------------


def test_chercher_sans_terme_commande():
    ajouter("une note")
    resultat = carnet("chercher")
    assert resultat.returncode == 2
    assert resultat.stdout == b""
    assert resultat.stderr != b""


def test_chercher_sans_terme_main(capsys):
    with pytest.raises(SystemExit) as sortie:
        main(["chercher"])
    assert sortie.value.code == 2
    assert capsys.readouterr().out == ""


@pytest.mark.parametrize("terme", ["", " ", "   ", "\t", "\n", " \t\n "])
def test_chercher_terme_vide_ou_blanc_main(terme, capsys):
    ajouter_main(capsys, "une note", "deux mots ici")
    assert main(["chercher", terme]) == 2
    capture = capsys.readouterr()
    assert capture.out == ""
    assert "le terme cherché ne peut pas être vide" in capture.err


@pytest.mark.parametrize("terme", ["", "   "])
def test_chercher_terme_vide_ou_blanc_commande(terme):
    ajouter("une note", "deux mots ici")
    resultat = carnet("chercher", terme)
    assert resultat.returncode == 2
    assert resultat.stdout == b""
    assert "le terme cherché ne peut pas être vide".encode("utf-8") in resultat.stderr


# --- Critère 5 : stockage illisible -------------------------------------------


def test_chercher_fichier_json_invalide_code_1(carnet_isole):
    ajouter("une note")
    carnet_isole.write_bytes(b"{ pas du json")
    resultat = carnet("chercher", "note")
    assert resultat.returncode == 1
    assert resultat.stdout == b""
    erreur = resultat.stderr.decode("utf-8")
    assert erreur.startswith("carnet : erreur : ")
    assert "n'est pas un JSON valide" in erreur
    assert carnet_isole.read_bytes() == b"{ pas du json"


def test_chercher_fichier_illisible_dossier(carnet_isole, capsys):
    carnet_isole.mkdir()
    assert main(["chercher", "note"]) == 1
    capture = capsys.readouterr()
    assert capture.out == ""
    assert "carnet : erreur : impossible de lire le carnet" in capture.err


def test_chercher_fichier_illisible_simule(carnet_isole, capsys, monkeypatch):
    """Lecture refusée (droits), indépendamment de l'utilisateur qui lance les tests."""
    ajouter_main(capsys, "une note")
    from pathlib import Path

    def refuse(self):
        raise PermissionError(13, "Permission non accordée")

    monkeypatch.setattr(Path, "read_bytes", refuse)
    assert main(["chercher", "note"]) == 1
    capture = capsys.readouterr()
    assert capture.out == ""
    assert "impossible de lire le carnet" in capture.err
    assert "Permission non accordée" in capture.err


@pytest.mark.parametrize(
    "contenu",
    [b"\xff\xfe\x00", b'{"texte": "x"}', b'[{"texte": 3}]', b"[1, 2]"],
)
def test_chercher_contenu_invalide_code_1(carnet_isole, contenu, capsys):
    carnet_isole.write_bytes(contenu)
    assert main(["chercher", "x"]) == 1
    capture = capsys.readouterr()
    assert capture.out == ""
    assert capture.err.startswith("carnet : erreur : le carnet ")
    assert carnet_isole.read_bytes() == contenu
