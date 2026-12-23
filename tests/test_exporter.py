"""Tests de l'export Markdown : `render_markdown` et `carnet exporter`.

Les notes des tests de bout en bout sont toujours créées avec `carnet ajouter`.
"""

import errno
import json
import os
import shutil
import stat
import subprocess
import sys
import time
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
    # Session 09 : `lister` préfixe chaque note de `N. ` ; on retire ces préfixes.
    lignes = capsys.readouterr().out.splitlines()
    assert [ligne.split(". ", 1)[0] for ligne in lignes] == [
        str(numero) for numero in range(1, len(textes) + 1)
    ]
    listees = [ligne.split(". ", 1)[1] for ligne in lignes]
    assert listees == textes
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
    ouverture_originale = os.open

    # Depuis la session 07, l'export n'écrit plus par `Path.write_bytes` mais par un
    # fichier temporaire ouvert avec `os.open` : c'est cette ouverture qui est refusée.
    def refuse(chemin, *arguments, **options):
        if Path(chemin).parent == tmp_path:
            raise PermissionError(13, "Permission non accordée")
        return ouverture_originale(chemin, *arguments, **options)

    monkeypatch.setattr(os, "open", refuse)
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
    assert lister.stdout.decode("utf-8") == "1. Première note\n2. Deuxième note\n"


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


# --- Session 07 : écriture atomique de l'export (retour 3) --------------------

POSIX_SEULEMENT = pytest.mark.skipif(
    sys.platform == "win32", reason="RLIMIT_FSIZE, os.mkfifo et umask : POSIX seulement"
)
ANCIEN_CONTENU = "CONTENU IMPORTANT à ne pas perdre\n".encode("utf-8")
NOTE_LONGUE = "note numéro {} avec un peu de texte pour grossir l'export"


def remplir_carnet(chemin, nombre):
    """Écrit directement un carnet de `nombre` notes, au format du stockage.

    Exception à la règle d'en-tête : 2000 appels à `carnet ajouter` seraient trop
    lents ; le format est celui que relit `storage.load_notes`.
    """
    textes = [NOTE_LONGUE.format(i) for i in range(1, nombre + 1)]
    chemin.write_text(
        json.dumps([{"texte": t} for t in textes], ensure_ascii=False), encoding="utf-8"
    )
    return textes


def exporter_sous_limite(cible, limite, cwd):
    """Lance `carnet.cli.main(["exporter", cible])` dans un sous-processus limité.

    `RLIMIT_FSIZE` borne la taille des fichiers écrits ; `SIGXFSZ` est ignoré (ce que
    CPython fait déjà au démarrage), donc l'écriture qui dépasse lève `EFBIG`.
    """
    script = (
        "import resource, signal, sys\n"
        "signal.signal(signal.SIGXFSZ, signal.SIG_IGN)\n"
        f"resource.setrlimit(resource.RLIMIT_FSIZE, ({limite}, {limite}))\n"
        "from carnet.cli import main\n"
        "sys.exit(main(['exporter', sys.argv[1]]))\n"
    )
    environnement = {**os.environ, "PYTHONDONTWRITEBYTECODE": "1"}
    return subprocess.run(
        [sys.executable, "-c", script, str(cible)],
        capture_output=True,
        timeout=60,
        cwd=cwd,
        env=environnement,
    )


def echec_d_ecriture_attendu(sortie_erreur, chemin_saisi):
    """Message d'erreur d'écriture en français, sur une seule ligne."""
    assert sortie_erreur.startswith(f"carnet : erreur : impossible d'écrire le fichier « {chemin_saisi} » : ")
    assert "la destination n'a pas été modifiée" in sortie_erreur
    assert sortie_erreur.endswith("\n") and sortie_erreur.count("\n") == 1


@POSIX_SEULEMENT
def test_retour_3_ecriture_interrompue_garde_l_ancien_contenu(tmp_path, carnet_isole):
    """Rejoue le retour 3 de `spec/retours-01.md` : 2000 notes, limite de 4096 octets."""
    textes = remplir_carnet(carnet_isole, 2000)
    assert len(render_markdown(textes).encode("utf-8")) > 100_000
    cible = tmp_path / "export.md"
    cible.write_bytes(ANCIEN_CONTENU)
    noms_avant = sorted(os.listdir(tmp_path))
    resultat = exporter_sous_limite(cible, 4096, tmp_path)
    # Ancien code (`9274fc8`) : export.md tronqué à 4096 octets, ancien contenu perdu.
    assert cible.read_bytes() == ANCIEN_CONTENU, f"destination modifiée : {cible.stat().st_size} octets"
    assert sorted(os.listdir(tmp_path)) == noms_avant
    assert resultat.returncode == 1, resultat
    assert resultat.stdout == b""
    echec_d_ecriture_attendu(resultat.stderr.decode("utf-8"), cible)


@POSIX_SEULEMENT
def test_ecriture_interrompue_destination_absente_non_creee(tmp_path, carnet_isole):
    remplir_carnet(carnet_isole, 2000)
    noms_avant = sorted(os.listdir(tmp_path))
    resultat = exporter_sous_limite("neuf.md", 4096, tmp_path)
    assert resultat.returncode == 1, resultat
    echec_d_ecriture_attendu(resultat.stderr.decode("utf-8"), "neuf.md")
    assert not (tmp_path / "neuf.md").exists()
    assert sorted(os.listdir(tmp_path)) == noms_avant


@POSIX_SEULEMENT
def test_export_sous_une_limite_suffisante_reussit(tmp_path, carnet_isole):
    """Témoin : la même limite, assez grande, laisse passer l'export complet."""
    textes = remplir_carnet(carnet_isole, 20)
    cible = tmp_path / "export.md"
    cible.write_bytes(ANCIEN_CONTENU)
    resultat = exporter_sous_limite(cible, 1_000_000, tmp_path)
    assert resultat.returncode == 0, resultat
    assert cible.read_bytes() == render_markdown(textes).encode("utf-8")


def ecriture_partielle_puis_echec(monkeypatch, numero_erreur):
    """Remplace `os.write` : la 1re écriture n'écrit que la moitié, la 2e échoue."""
    ecriture_originale = os.write
    appels = []

    def ecrit(descripteur, donnees):
        appels.append(len(donnees))
        if len(appels) == 1:
            return ecriture_originale(descripteur, bytes(donnees[: len(donnees) // 2]))
        raise OSError(numero_erreur, os.strerror(numero_erreur))

    monkeypatch.setattr(os, "write", ecrit)
    return appels


def test_echec_simule_en_cours_d_ecriture_garde_l_ancien_contenu(tmp_path, capsys, monkeypatch):
    ajouter_main(capsys, "Première note", "Deuxième\nsur deux lignes")
    cible = tmp_path / "export.md"
    cible.write_bytes(ANCIEN_CONTENU)
    noms_avant = sorted(os.listdir(tmp_path))
    appels = ecriture_partielle_puis_echec(monkeypatch, errno.ENOSPC)
    assert main(["exporter", str(cible)]) == 1
    monkeypatch.undo()
    assert len(appels) == 2, "l'écriture partielle doit avoir eu lieu avant l'échec"
    sortie = capsys.readouterr()
    assert sortie.out == ""
    echec_d_ecriture_attendu(sortie.err, cible)
    assert os.strerror(errno.ENOSPC) in sortie.err
    assert cible.read_bytes() == ANCIEN_CONTENU
    assert sorted(os.listdir(tmp_path)) == noms_avant


def test_echec_simule_destination_absente_non_creee(tmp_path, capsys, monkeypatch):
    ajouter_main(capsys, "une note")
    noms_avant = sorted(os.listdir(tmp_path))
    ecriture_partielle_puis_echec(monkeypatch, errno.EFBIG)
    assert main(["exporter", str(tmp_path / "neuf.md")]) == 1
    monkeypatch.undo()
    echec_d_ecriture_attendu(capsys.readouterr().err, tmp_path / "neuf.md")
    assert sorted(os.listdir(tmp_path)) == noms_avant


def test_echec_simule_du_renommage_ne_laisse_pas_de_temporaire(tmp_path, capsys, monkeypatch):
    ajouter_main(capsys, "une note")
    cible = tmp_path / "export.md"
    cible.write_bytes(ANCIEN_CONTENU)
    noms_avant = sorted(os.listdir(tmp_path))

    def refuse(source, destination):
        raise PermissionError(errno.EACCES, os.strerror(errno.EACCES))

    monkeypatch.setattr(os, "replace", refuse)
    assert main(["exporter", str(cible)]) == 1
    monkeypatch.undo()
    echec_d_ecriture_attendu(capsys.readouterr().err, cible)
    assert cible.read_bytes() == ANCIEN_CONTENU
    assert sorted(os.listdir(tmp_path)) == noms_avant


def test_temporaire_cache_dans_le_dossier_de_la_cible_puis_fsync(tmp_path, capsys, monkeypatch):
    """Le temporaire est `.<nom>.<aléa>.tmp`, synchronisé avant le renommage."""
    ajouter_main(capsys, "une note")
    evenements = []
    fsync_original, replace_original = os.fsync, os.replace

    def fsync(descripteur):
        evenements.append("fsync")
        return fsync_original(descripteur)

    def replace(source, destination):
        evenements.append(("replace", Path(source), Path(destination)))
        return replace_original(source, destination)

    monkeypatch.setattr(os, "fsync", fsync)
    monkeypatch.setattr(os, "replace", replace)
    cible = tmp_path / "export.md"
    assert main(["exporter", str(cible)]) == 0
    monkeypatch.undo()
    assert evenements[0] == "fsync"
    _, source, destination = evenements[1]
    assert destination == cible.resolve()
    assert source.parent == cible.resolve().parent
    assert source.name.startswith(".export.md.") and source.name.endswith(".tmp")


@POSIX_SEULEMENT
@pytest.mark.parametrize("masque, droits", [(0o022, 0o644), (0o077, 0o600)])
def test_droits_d_une_creation_ordinaire(tmp_path, capsys, masque, droits):
    textes = ["Première note", "Deuxième\nsur deux lignes"]
    ajouter_main(capsys, *textes)
    cible = tmp_path / "export.md"
    ancien_masque = os.umask(masque)
    try:
        assert main(["exporter", str(cible)]) == 0
    finally:
        os.umask(ancien_masque)
    assert stat.S_IMODE(os.stat(cible).st_mode) == droits
    assert cible.read_bytes() == render_markdown(textes).encode("utf-8")


@POSIX_SEULEMENT
def test_droits_d_un_fichier_remplace_sous_umask_022(tmp_path, capsys):
    """Un fichier remplacé prend les droits d'une création, pas les siens (hors périmètre)."""
    ajouter_main(capsys, "une note")
    cible = tmp_path / "export.md"
    cible.write_bytes(ANCIEN_CONTENU)
    os.chmod(cible, 0o600)
    ancien_masque = os.umask(0o022)
    try:
        assert main(["exporter", str(cible)]) == 0
    finally:
        os.umask(ancien_masque)
    assert stat.S_IMODE(os.stat(cible).st_mode) == 0o644


def test_lien_symbolique_conserve_et_cible_remplacee(tmp_path, capsys):
    textes = ["Première note", "Deuxième\nsur deux lignes"]
    ajouter_main(capsys, *textes)
    sous = tmp_path / "ailleurs"
    sous.mkdir()
    reelle = sous / "cible.md"
    reelle.write_bytes(ANCIEN_CONTENU)
    lien = tmp_path / "lien.md"
    os.symlink(reelle, lien)
    assert main(["exporter", str(lien)]) == 0
    assert os.path.islink(lien)
    assert os.readlink(lien) == str(reelle)
    assert reelle.read_bytes() == render_markdown(textes).encode("utf-8")
    assert sorted(set(os.listdir(tmp_path)) - {".notes.json.lock"}) == ["ailleurs", "lien.md", "notes.json"]
    assert os.listdir(sous) == ["cible.md"]


def test_lien_symbolique_relatif_vers_fichier_absent(tmp_path, capsys):
    """Un lien pendant reste un lien ; sa cible est créée."""
    ajouter_main(capsys, "une note")
    lien = tmp_path / "lien.md"
    os.symlink("cible.md", lien)
    assert main(["exporter", str(lien)]) == 0
    assert os.path.islink(lien)
    assert (tmp_path / "cible.md").read_text(encoding="utf-8") == render_markdown(["une note"])


def refus_non_ordinaire_attendu(sortie_erreur, chemin_saisi):
    assert sortie_erreur == (
        f"carnet : erreur : impossible d'écrire le fichier « {chemin_saisi} » : "
        "ce n'est pas un fichier ordinaire (dossier, tube nommé ou fichier spécial) ; "
        "rien n'a été modifié\n"
    )


def test_destination_dossier_refusee_sans_rien_modifier(tmp_path, capsys):
    ajouter_main(capsys, "une note")
    dossier = tmp_path / "dossier.md"
    dossier.mkdir()
    (dossier / "dedans.txt").write_bytes(ANCIEN_CONTENU)
    noms_avant = sorted(os.listdir(tmp_path))
    assert main(["exporter", str(dossier)]) == 1
    sortie = capsys.readouterr()
    assert sortie.out == ""
    refus_non_ordinaire_attendu(sortie.err, dossier)
    assert os.listdir(dossier) == ["dedans.txt"]
    assert (dossier / "dedans.txt").read_bytes() == ANCIEN_CONTENU
    assert sorted(os.listdir(tmp_path)) == noms_avant


def test_lien_symbolique_vers_un_dossier_refuse(tmp_path, capsys):
    ajouter_main(capsys, "une note")
    dossier = tmp_path / "dossier"
    dossier.mkdir()
    lien = tmp_path / "lien.md"
    os.symlink(dossier, lien)
    assert main(["exporter", str(lien)]) == 1
    refus_non_ordinaire_attendu(capsys.readouterr().err, lien)
    assert os.path.islink(lien) and os.listdir(dossier) == []


@POSIX_SEULEMENT
def test_destination_tube_nomme_refusee_sans_blocage(tmp_path):
    """Le refus intervient avant toute ouverture : pas d'attente d'un lecteur."""
    ajouter("une note")
    tube = tmp_path / "tube.md"
    os.mkfifo(tube)
    noms_avant = sorted(os.listdir(tmp_path))
    debut = time.monotonic()
    resultat = subprocess.run(
        [shutil.which("carnet"), "exporter", str(tube)], capture_output=True, timeout=10
    )
    assert time.monotonic() - debut < 10
    assert resultat.returncode == 1, resultat
    assert resultat.stdout == b""
    refus_non_ordinaire_attendu(resultat.stderr.decode("utf-8"), tube)
    assert stat.S_ISFIFO(os.lstat(tube).st_mode)
    assert sorted(os.listdir(tmp_path)) == noms_avant


@POSIX_SEULEMENT
def test_destination_fichier_special_refusee(tmp_path, capsys):
    ajouter_main(capsys, "une note")
    assert main(["exporter", "/dev/null"]) == 1
    refus_non_ordinaire_attendu(capsys.readouterr().err, "/dev/null")
