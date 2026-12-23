"""Tests de l'export Markdown : `render_markdown` et `carnet exporter`.

Les notes des tests de bout en bout sont toujours créées avec `carnet ajouter`.
"""

import os
import shutil
import subprocess
import sys
from pathlib import Path

import pytest

from carnet.cli import main
from carnet.export import render_markdown

ATTENDU_DEUX_NOTES = (
    "# Carnet de notes\n"
    "\n"
    "## Note 1\n"
    "\n"
    "Première note\n"
    "\n"
    "## Note 2\n"
    "\n"
    "Deuxième\nsur deux lignes\n"
)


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


# --- Fonction pure render_markdown --------------------------------------------


def test_render_markdown_deux_notes():
    assert render_markdown(["Première note", "Deuxième\nsur deux lignes"]) == ATTENDU_DEUX_NOTES


def test_render_markdown_carnet_vide():
    assert render_markdown([]) == "# Carnet de notes\n"


def test_render_markdown_texte_recopie_sans_echappement_ni_strip():
    texte = "  *gras* _souligné_ # pas un titre <b>html</b> \\ `code`  \n"
    assert render_markdown([texte]) == f"# Carnet de notes\n\n## Note 1\n\n{texte}\n"


def test_render_markdown_numerotation_et_ordre():
    notes = [f"note {i}" for i in range(1, 13)]
    rendu = render_markdown(notes)
    titres = [ligne for ligne in rendu.split("\n") if ligne.startswith("## ")]
    assert titres == [f"## Note {i}" for i in range(1, 13)]
    positions = [rendu.index(f"\n\nnote {i}\n") for i in range(1, 13)]
    assert positions == sorted(positions)
    assert rendu.endswith("note 12\n")


def test_render_markdown_ne_modifie_pas_la_liste():
    notes = [" a ", "b"]
    copie = list(notes)
    render_markdown(notes)
    assert notes == copie


# --- Critères 1 et 2 : export complet, structure exacte, UTF-8 ----------------


def test_exporter_commande_ecrit_le_fichier_attendu(tmp_path):
    ajouter("Première note", "Deuxième\nsur deux lignes")
    cible = tmp_path / "export.md"
    resultat = carnet("exporter", str(cible))
    assert resultat.returncode == 0, resultat.stderr
    assert resultat.stdout == f"Notes exportées dans {cible}.\n".encode("utf-8")
    assert resultat.stderr == b""
    assert cible.read_bytes() == ATTENDU_DEUX_NOTES.encode("utf-8")


def test_exporter_main_affiche_le_chemin_tel_que_saisi(tmp_path, capsys, monkeypatch):
    ajouter_main(capsys, "une note")
    monkeypatch.chdir(tmp_path)
    assert main(["exporter", "./sortie.md"]) == 0
    sortie = capsys.readouterr()
    assert sortie.out == "Notes exportées dans ./sortie.md.\n"
    assert sortie.err == ""
    assert (tmp_path / "sortie.md").read_text(encoding="utf-8") == (
        "# Carnet de notes\n\n## Note 1\n\nune note\n"
    )


def test_exporter_utf8_accents_et_texte_exact(tmp_path, capsys):
    textes = ["  café crème ☕ — été  ", "ligne 1\nligne 2\n", "*pas* d'échappement #"]
    ajouter_main(capsys, *textes)
    cible = tmp_path / "accents.md"
    assert main(["exporter", str(cible)]) == 0
    attendu = "# Carnet de notes\n" + "".join(
        f"\n## Note {i}\n\n{texte}\n" for i, texte in enumerate(textes, start=1)
    )
    assert cible.read_bytes() == attendu.encode("utf-8")
    assert cible.read_bytes().decode("utf-8") == attendu


def test_exporter_contient_toutes_les_notes_comme_lister(tmp_path, capsys):
    textes = [f"note numéro {i}" for i in range(1, 8)]
    ajouter_main(capsys, *textes)
    assert main(["lister"]) == 0
    listees = capsys.readouterr().out.splitlines()
    cible = tmp_path / "toutes.md"
    assert main(["exporter", str(cible)]) == 0
    assert cible.read_text(encoding="utf-8") == render_markdown(listees)


def test_exporter_par_module_python(tmp_path):
    ajouter("Première note", "Deuxième\nsur deux lignes")
    cible = tmp_path / "module.md"
    resultat = subprocess.run(
        [sys.executable, "-m", "carnet", "exporter", str(cible)],
        capture_output=True,
        timeout=60,
    )
    assert resultat.returncode == 0, resultat.stderr
    assert cible.read_bytes() == ATTENDU_DEUX_NOTES.encode("utf-8")


def test_exporter_ne_modifie_pas_le_carnet(tmp_path, carnet_isole, capsys):
    ajouter_main(capsys, "a", "b")
    avant = carnet_isole.read_bytes()
    assert main(["exporter", str(tmp_path / "x.md")]) == 0
    assert carnet_isole.read_bytes() == avant


# --- Critère 3 : carnet vide --------------------------------------------------


def test_exporter_carnet_vide_fichier_absent(tmp_path, carnet_isole):
    cible = tmp_path / "vide.md"
    resultat = carnet("exporter", str(cible))
    assert resultat.returncode == 0, resultat.stderr
    assert cible.read_bytes() == b"# Carnet de notes\n"
    assert not carnet_isole.exists()


def test_exporter_carnet_vide_liste_vide(tmp_path, carnet_isole, capsys):
    carnet_isole.write_text("[]\n", encoding="utf-8")
    cible = tmp_path / "vide.md"
    assert main(["exporter", str(cible)]) == 0
    assert cible.read_text(encoding="utf-8") == "# Carnet de notes\n"


# --- Critère 4 : écrasement, chemin manquant ----------------------------------


def test_exporter_ecrase_un_fichier_existant(tmp_path):
    ajouter("Première note", "Deuxième\nsur deux lignes")
    cible = tmp_path / "export.md"
    cible.write_text("ancien contenu bien plus long que le nouveau\n" * 100, encoding="utf-8")
    resultat = carnet("exporter", str(cible))
    assert resultat.returncode == 0, resultat.stderr
    assert cible.read_bytes() == ATTENDU_DEUX_NOTES.encode("utf-8")


def test_exporter_sans_chemin_commande():
    resultat = carnet("exporter")
    assert resultat.returncode == 2
    assert resultat.stdout == b""
    assert b"usage" in resultat.stderr


def test_exporter_sans_chemin_main(capsys):
    with pytest.raises(SystemExit) as sortie:
        main(["exporter"])
    assert sortie.value.code == 2
    assert "usage" in capsys.readouterr().err


def test_exporter_chemin_vide(capsys, tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)
    assert main(["exporter", ""]) == 2
    sortie = capsys.readouterr()
    assert sortie.out == ""
    assert "le chemin du fichier ne peut pas être vide" in sortie.err
    assert list(tmp_path.iterdir()) == []


# --- Critère 5 : dossier parent absent, stockage illisible, erreur d'écriture -


def test_exporter_dossier_parent_absent_commande(tmp_path):
    ajouter("une note")
    absent = tmp_path / "absent"
    resultat = carnet("exporter", str(absent / "x.md"))
    assert resultat.returncode == 1
    assert resultat.stdout == b""
    erreur = resultat.stderr.decode("utf-8")
    assert "carnet : erreur : le dossier" in erreur
    assert "n'existe pas" in erreur
    assert not absent.exists()


def test_exporter_parent_est_un_fichier(tmp_path, capsys):
    ajouter_main(capsys, "une note")
    fichier = tmp_path / "fichier"
    fichier.write_text("x", encoding="utf-8")
    assert main(["exporter", str(fichier / "x.md")]) == 1
    sortie = capsys.readouterr()
    assert sortie.out == ""
    assert "n'est pas un dossier" in sortie.err
    assert fichier.read_text(encoding="utf-8") == "x"


def test_exporter_stockage_json_invalide_commande(tmp_path, carnet_isole):
    carnet_isole.write_text("{", encoding="utf-8")
    cible = tmp_path / "y.md"
    resultat = carnet("exporter", str(cible))
    assert resultat.returncode == 1
    assert resultat.stdout == b""
    assert "n'est pas un JSON valide" in resultat.stderr.decode("utf-8")
    assert not cible.exists()
    assert carnet_isole.read_text(encoding="utf-8") == "{"


@pytest.mark.parametrize(
    "contenu",
    [
        b"\xff\xfe pas de l'UTF-8",
        b'{"texte": "pas une liste"}',
        b'[{"autre": "x"}]',
        b'["texte nu"]',
    ],
)
def test_exporter_stockage_invalide_main(tmp_path, carnet_isole, contenu, capsys):
    carnet_isole.write_bytes(contenu)
    cible = tmp_path / "y.md"
    assert main(["exporter", str(cible)]) == 1
    sortie = capsys.readouterr()
    assert sortie.out == ""
    assert sortie.err.startswith("carnet : erreur : le carnet")
    assert not cible.exists()


def test_exporter_stockage_illisible_dossier(tmp_path, carnet_isole, capsys):
    carnet_isole.mkdir()
    cible = tmp_path / "y.md"
    assert main(["exporter", str(cible)]) == 1
    assert "impossible de lire le carnet" in capsys.readouterr().err
    assert not cible.exists()


def test_exporter_stockage_illisible_simule(tmp_path, carnet_isole, capsys, monkeypatch):
    ajouter_main(capsys, "une note")
    lecture_originale = Path.read_bytes

    def refuse(self):
        if self == carnet_isole:
            raise PermissionError(13, "Permission non accordée")
        return lecture_originale(self)

    monkeypatch.setattr(Path, "read_bytes", refuse)
    cible = tmp_path / "y.md"
    assert main(["exporter", str(cible)]) == 1
    assert "impossible de lire le carnet" in capsys.readouterr().err
    assert not cible.exists()


def test_exporter_note_non_encodable(tmp_path, carnet_isole, capsys):
    # JSON valide contenant une demi-paire de substitution, non encodable en UTF-8.
    carnet_isole.write_text('[{"texte": "a\\ud800b"}]', encoding="utf-8")
    cible = tmp_path / "y.md"
    assert main(["exporter", str(cible)]) == 1
    assert "non encodables en UTF-8" in capsys.readouterr().err
    assert not cible.exists()


def test_exporter_chemin_est_un_dossier(tmp_path, capsys):
    ajouter_main(capsys, "une note")
    dossier = tmp_path / "dossier"
    dossier.mkdir()
    assert main(["exporter", str(dossier)]) == 1
    sortie = capsys.readouterr()
    assert sortie.out == ""
    assert "carnet : erreur : impossible d'écrire le fichier" in sortie.err
    assert dossier.is_dir()


def test_exporter_erreur_d_ecriture_simulee(tmp_path, capsys, monkeypatch):
    ajouter_main(capsys, "une note")

    def refuse(self, donnees):
        raise PermissionError(13, "Permission non accordée")

    monkeypatch.setattr(Path, "write_bytes", refuse)
    cible = tmp_path / "y.md"
    assert main(["exporter", str(cible)]) == 1
    sortie = capsys.readouterr()
    assert sortie.out == ""
    assert "impossible d'écrire le fichier" in sortie.err
    assert "Permission non accordée" in sortie.err
    assert not cible.exists()


def test_exporter_aide_en_francais(capsys):
    with pytest.raises(SystemExit) as sortie:
        main(["exporter", "--help"])
    assert sortie.value.code == 0
    aide = capsys.readouterr().out
    assert "fichier Markdown" in aide
    assert "chemin" in aide


# --- Session 06 : refus d'un export vers le fichier du carnet (retour 1) -------


def refus_attendu(resultat, chemin_saisi):
    """Vérifie le refus : code 1, rien sur la sortie standard, message en français."""
    assert resultat.returncode == 1, resultat
    assert resultat.stdout == b""
    erreur = resultat.stderr.decode("utf-8")
    assert erreur.startswith("carnet : erreur : ")
    assert f"« {chemin_saisi} »" in erreur
    assert "fichier du carnet" in erreur
    assert erreur.endswith("\n") and erreur.count("\n") == 1


def test_retour_1_export_vers_le_carnet_le_laisse_lisible(carnet_isole):
    """Rejoue les étapes du retour 1 de `spec/retours-01.md`."""
    ajouter("Première note", "Deuxième note")
    avant = carnet_isole.read_bytes()
    resultat = carnet("exporter", str(carnet_isole))
    refus_attendu(resultat, str(carnet_isole))
    assert carnet_isole.read_bytes() == avant
    lister = carnet("lister")
    assert lister.returncode == 0, lister.stderr
    assert lister.stdout.decode("utf-8") == "Première note\nDeuxième note\n"


def test_refus_meme_chemin_textuel_main(carnet_isole, capsys):
    ajouter_main(capsys, "a", "b")
    avant = carnet_isole.read_bytes()
    assert main(["exporter", str(carnet_isole)]) == 1
    sortie = capsys.readouterr()
    assert sortie.out == ""
    assert sortie.err == (
        f"carnet : erreur : « {carnet_isole} » est le fichier du carnet ; "
        "export refusé pour ne pas écraser les notes\n"
    )
    assert carnet_isole.read_bytes() == avant


@pytest.mark.parametrize(
    "chemin_saisi",
    ["notes.json", "./notes.json", "sous/../notes.json", "sous/../../{nom}/notes.json"],
)
def test_refus_chemin_relatif_ou_avec_points(tmp_path, carnet_isole, monkeypatch, chemin_saisi):
    ajouter("a", "b")
    (tmp_path / "sous").mkdir()
    chemin_saisi = chemin_saisi.format(nom=tmp_path.name)
    monkeypatch.chdir(tmp_path)
    avant = carnet_isole.read_bytes()
    refus_attendu(carnet("exporter", chemin_saisi), chemin_saisi)
    assert carnet_isole.read_bytes() == avant


def test_refus_carnet_designe_par_chemin_relatif(tmp_path, monkeypatch):
    """`CARNET_FICHIER` relatif, export par chemin absolu vers le même fichier."""
    monkeypatch.chdir(tmp_path)
    monkeypatch.setenv("CARNET_FICHIER", "travail.json")
    ajouter("a")
    cible = tmp_path / "travail.json"
    avant = cible.read_bytes()
    refus_attendu(carnet("exporter", str(cible)), str(cible))
    assert cible.read_bytes() == avant


def test_refus_lien_symbolique_vers_le_carnet(tmp_path, carnet_isole):
    ajouter("a", "b")
    lien = tmp_path / "lien.md"
    os.symlink(carnet_isole, lien)
    avant = carnet_isole.read_bytes()
    refus_attendu(carnet("exporter", str(lien)), str(lien))
    assert carnet_isole.read_bytes() == avant
    assert lien.is_symlink()


def test_refus_carnet_lui_meme_lien_symbolique(tmp_path, monkeypatch):
    """`CARNET_FICHIER` est un lien symbolique ; l'export vise le fichier réel."""
    reel = tmp_path / "reel.json"
    lien = tmp_path / "lien.json"
    monkeypatch.setenv("CARNET_FICHIER", str(reel))
    ajouter("a")
    os.symlink(reel, lien)
    monkeypatch.setenv("CARNET_FICHIER", str(lien))
    avant = reel.read_bytes()
    refus_attendu(carnet("exporter", str(reel)), str(reel))
    assert reel.read_bytes() == avant


def test_refus_lien_physique_vers_le_carnet(tmp_path, carnet_isole):
    ajouter("a", "b")
    lien = tmp_path / "physique.md"
    os.link(carnet_isole, lien)
    assert os.path.samefile(lien, carnet_isole)
    avant = carnet_isole.read_bytes()
    refus_attendu(carnet("exporter", str(lien)), str(lien))
    assert carnet_isole.read_bytes() == avant
    assert lien.read_bytes() == avant


def test_refus_carnet_absent_ne_cree_rien(tmp_path, carnet_isole):
    assert not carnet_isole.exists()
    refus_attendu(carnet("exporter", str(carnet_isole)), str(carnet_isole))
    assert not carnet_isole.exists()
    assert list(tmp_path.iterdir()) == []


def test_refus_carnet_absent_chemin_relatif(tmp_path, carnet_isole, monkeypatch):
    monkeypatch.chdir(tmp_path)
    refus_attendu(carnet("exporter", "./notes.json"), "./notes.json")
    assert not carnet_isole.exists()


def test_refus_carnet_par_defaut_xdg(tmp_path, monkeypatch):
    """Sans `CARNET_FICHIER`, le carnet est sous `XDG_DATA_HOME`."""
    monkeypatch.delenv("CARNET_FICHIER")
    ajouter("a")
    reel = tmp_path / "xdg-data" / "carnet" / "notes.json"
    avant = reel.read_bytes()
    refus_attendu(carnet("exporter", str(reel)), str(reel))
    assert reel.read_bytes() == avant


def test_export_vers_un_autre_fichier_du_meme_dossier_reste_permis(tmp_path, carnet_isole):
    """Critère 4 : un nom voisin du carnet n'est pas le carnet ; il est écrasé."""
    ajouter("Première note", "Deuxième\nsur deux lignes")
    voisin = tmp_path / "notes.json.md"
    voisin.write_text("ancien\n", encoding="utf-8")
    copie = tmp_path / "copie.json"
    copie.write_bytes(carnet_isole.read_bytes())
    for cible in (voisin, copie):
        resultat = carnet("exporter", str(cible))
        assert resultat.returncode == 0, resultat.stderr
        assert cible.read_bytes() == ATTENDU_DEUX_NOTES.encode("utf-8")
    assert carnet("lister").returncode == 0


def test_export_vers_lien_symbolique_ailleurs_reste_permis(tmp_path):
    ajouter("Première note", "Deuxième\nsur deux lignes")
    autre = tmp_path / "autre.md"
    autre.write_text("ancien\n", encoding="utf-8")
    lien = tmp_path / "lien.md"
    os.symlink(autre, lien)
    resultat = carnet("exporter", str(lien))
    assert resultat.returncode == 0, resultat.stderr
    assert autre.read_bytes() == ATTENDU_DEUX_NOTES.encode("utf-8")


def test_export_vers_une_boucle_de_liens_ne_plante_pas(tmp_path, carnet_isole, capsys):
    """Une boucle de liens symboliques n'est pas le carnet : erreur d'écriture, code 1."""
    ajouter_main(capsys, "a")
    os.symlink(tmp_path / "boucle2", tmp_path / "boucle1")
    os.symlink(tmp_path / "boucle1", tmp_path / "boucle2")
    avant = carnet_isole.read_bytes()
    assert main(["exporter", str(tmp_path / "boucle1")]) == 1
    sortie = capsys.readouterr()
    assert sortie.out == ""
    assert sortie.err.startswith(f"carnet : erreur : impossible d'écrire le fichier « {tmp_path / 'boucle1'} »")
    assert carnet_isole.read_bytes() == avant
