"""Tests du guide utilisateur `docs/GUIDE.md`.

Convention des blocs ```bash du guide :

- une ligne dont le premier mot, après d'éventuelles affectations `NOM=valeur`, est
  `carnet` est une commande ; elle est rejouée par ces tests ;
- les lignes de commentaire `# …` qui suivent une commande sont sa sortie attendue
  (sortie standard et sortie d'erreur mêlées) ; le caractère `…` y remplace un texte
  quelconque ;
- le code de sortie attendu est 0, sauf mention `# code de sortie : N` en fin de ligne
  de commande ;
- les autres lignes (installation, `export`, etc.) ne sont pas exécutées.
"""

import argparse
import os
import re
import shlex
import shutil
import subprocess
from dataclasses import dataclass, field
from pathlib import Path

import pytest

from carnet.cli import build_parser

RACINE = Path(__file__).resolve().parent.parent
GUIDE = RACINE / "docs" / "GUIDE.md"
README = RACINE / "README.md"

AFFECTATION = re.compile(r"^[A-Za-z_][A-Za-z0-9_]*=")
CODE_DE_SORTIE = re.compile(r"#\s*code de sortie\s*:\s*(\d+)\s*$")
TITRE = re.compile(r"^(#{1,6})\s+(.*)$")


# --- Lecture du guide ---------------------------------------------------------


@dataclass
class Bloc:
    """Bloc de code délimité par ``` : langage, lignes et section qui le contient."""

    langage: str
    lignes: list[str]
    section: str


@dataclass
class Exemple:
    """Commande `carnet` d'un bloc ```bash, avec sa sortie et son code attendus."""

    ligne: str
    environnement: dict[str, str]
    arguments: list[str]
    code_attendu: int
    sortie_attendue: list[str] = field(default_factory=list)


def lire_blocs(texte: str) -> list[Bloc]:
    """Découpe un document Markdown en blocs de code, dans l'ordre."""
    blocs = []
    section = ""
    bloc = None
    for ligne in texte.splitlines():
        if bloc is None:
            if ligne.startswith("```"):
                bloc = Bloc(ligne[3:].strip(), [], section)
            elif titre := TITRE.match(ligne):
                section = titre.group(2).replace("`", "").strip()
        elif ligne.startswith("```"):
            blocs.append(bloc)
            bloc = None
        else:
            bloc.lignes.append(ligne)
    assert bloc is None, "bloc de code non fermé dans le guide"
    return blocs


def sections(texte: str) -> dict[str, str]:
    """Renvoie chaque titre (sans accents graves) et le texte de sa section.

    Une section s'étend jusqu'au titre suivant de niveau égal ou supérieur. Les
    lignes des blocs de code ne sont pas prises pour des titres.
    """
    titres = []
    dans_un_bloc = False
    lignes = texte.splitlines()
    for numero, ligne in enumerate(lignes):
        if ligne.startswith("```"):
            dans_un_bloc = not dans_un_bloc
        elif not dans_un_bloc and (titre := TITRE.match(ligne)):
            titres.append((numero, len(titre.group(1)), titre.group(2).replace("`", "").strip()))
    resultat = {}
    for index, (debut, niveau, nom) in enumerate(titres):
        fin = next(
            (autre for autre, autre_niveau, _ in titres[index + 1 :] if autre_niveau <= niveau),
            len(lignes),
        )
        resultat[nom] = "\n".join(lignes[debut + 1 : fin])
    return resultat


def analyser_commande(ligne: str) -> tuple[dict[str, str], list[str]] | None:
    """Renvoie (affectations, arguments) si la ligne est une commande `carnet`."""
    if ligne.lstrip().startswith("#"):
        return None
    try:
        mots = shlex.split(ligne, comments=True)
    except ValueError:
        return None
    environnement = {}
    while mots and AFFECTATION.match(mots[0]):
        nom, _, valeur = mots.pop(0).partition("=")
        environnement[nom] = valeur
    if not mots or mots[0] != "carnet":
        return None
    return environnement, mots[1:]


def exemples_du_bloc(bloc: Bloc) -> list[Exemple]:
    """Extrait les commandes `carnet` d'un bloc ```bash et leur sortie attendue."""
    exemples = []
    courant = None
    for ligne in bloc.lignes:
        commande = analyser_commande(ligne)
        if commande is not None:
            code = CODE_DE_SORTIE.search(ligne)
            courant = Exemple(
                ligne=ligne.strip(),
                environnement=commande[0],
                arguments=commande[1],
                code_attendu=int(code.group(1)) if code else 0,
            )
            exemples.append(courant)
        elif ligne.lstrip().startswith("#"):
            if courant is not None:
                commentaire = ligne.lstrip()[1:]
                courant.sortie_attendue.append(commentaire[1:] if commentaire.startswith(" ") else commentaire)
        else:
            # Autre commande (installation, export…) : ses commentaires ne la suivent pas.
            courant = None
    return exemples


def exemples_du_guide(texte: str) -> list[Exemple]:
    """Toutes les commandes `carnet` des blocs ```bash, dans l'ordre du guide."""
    return [
        exemple
        for bloc in lire_blocs(texte)
        if bloc.langage == "bash"
        for exemple in exemples_du_bloc(bloc)
    ]


# --- Lecture de l'analyseur d'arguments ---------------------------------------


def sous_commandes(parser: argparse.ArgumentParser) -> list[str]:
    """Noms des sous-commandes déclarées par l'analyseur, dans l'ordre."""
    noms = []
    for action in parser._actions:
        if isinstance(action, argparse._SubParsersAction):
            noms.extend(action.choices)
    return noms


def options_longues(parser: argparse.ArgumentParser) -> list[str]:
    """Options longues de la commande principale, sauf `--help`."""
    return [
        option
        for action in parser._actions
        for option in action.option_strings
        if option.startswith("--") and option != "--help"
    ]


def elements_a_documenter(parser: argparse.ArgumentParser) -> list[str]:
    """Sous-commandes puis options longues de premier niveau."""
    return sous_commandes(parser) + options_longues(parser)


def manques_du_guide(texte: str, elements: list[str]) -> list[str]:
    """Renvoie la description de chaque élément sans section ou sans exemple.

    Un élément `x` est documenté s'il existe un titre contenant `carnet x` et, dans
    cette section, un bloc ```bash avec une ligne qui commence par `carnet x`.
    """
    toutes = sections(texte)
    manques = []
    for element in elements:
        motif = re.compile(rf"(?<![\w-])carnet {re.escape(element)}(?![\w-])")
        titres = [nom for nom in toutes if motif.search(nom)]
        if not titres:
            manques.append(f"{element} : aucune section dont le titre contient « carnet {element} »")
            continue
        exemple_trouve = any(
            any(ligne.startswith(f"carnet {element}") and motif.match(ligne) for ligne in bloc.lignes)
            for nom in titres
            for bloc in lire_blocs(toutes[nom])
            if bloc.langage == "bash"
        )
        if not exemple_trouve:
            manques.append(f"{element} : aucun exemple « carnet {element} » dans un bloc bash de sa section")
    return manques


def sortie_conforme(attendue: list[str], obtenue: list[str]) -> bool:
    """Compare ligne à ligne ; `…` dans une ligne attendue remplace tout texte."""
    if len(attendue) != len(obtenue):
        return False
    return all(
        re.fullmatch(".*".join(map(re.escape, modele.split("…"))), ligne) is not None
        for modele, ligne in zip(attendue, obtenue)
    )


# --- Le guide couvre toute l'interface ----------------------------------------


def test_le_guide_existe_et_est_en_francais():
    texte = GUIDE.read_text(encoding="utf-8")
    assert texte.startswith("# Guide utilisateur du carnet")
    for mot in ("Installation", "Emplacement du fichier de notes", "Codes de sortie"):
        assert mot in texte


def test_l_analyseur_declare_les_commandes_attendues():
    """Garde-fou de la lecture de l'analyseur : la liste n'est jamais vide."""
    elements = elements_a_documenter(build_parser())
    assert {"ajouter", "lister", "chercher", "exporter", "supprimer", "--version"} <= set(
        elements
    )


@pytest.mark.parametrize("element", elements_a_documenter(build_parser()))
def test_chaque_commande_a_une_section_et_un_exemple(element):
    texte = GUIDE.read_text(encoding="utf-8")
    assert manques_du_guide(texte, [element]) == []


def test_tous_les_elements_de_l_analyseur_sont_documentes():
    texte = GUIDE.read_text(encoding="utf-8")
    assert manques_du_guide(texte, elements_a_documenter(build_parser())) == []


def test_une_commande_non_documentee_est_detectee():
    """Une sous-commande ajoutée à l'analyseur sans section fait échouer la vérification."""
    parser = build_parser()
    for action in parser._actions:
        if isinstance(action, argparse._SubParsersAction):
            action.add_parser("renommer")
    texte = GUIDE.read_text(encoding="utf-8")
    manques = manques_du_guide(texte, elements_a_documenter(parser))
    assert len(manques) == 1
    assert manques[0].startswith("renommer :")


def test_une_section_sans_exemple_est_detectee():
    texte = "# Guide\n\n## `carnet lister`\n\nAffiche les notes.\n\n```text\ncarnet lister\n```\n"
    assert manques_du_guide(texte, ["lister"]) == [
        "lister : aucun exemple « carnet lister » dans un bloc bash de sa section"
    ]


def test_un_exemple_hors_de_sa_section_ne_compte_pas():
    texte = (
        "# Guide\n\n## `carnet lister`\n\nAffiche les notes.\n\n"
        "## `carnet chercher`\n\n```bash\ncarnet lister\ncarnet chercher x\n```\n"
    )
    assert manques_du_guide(texte, ["lister", "chercher"]) == [
        "lister : aucun exemple « carnet lister » dans un bloc bash de sa section"
    ]


def test_un_nom_prefixe_ne_vaut_pas_section():
    texte = "# Guide\n\n## `carnet ajouter-tout`\n\n```bash\ncarnet ajouter-tout x\n```\n"
    assert manques_du_guide(texte, ["ajouter"]) == [
        "ajouter : aucune section dont le titre contient « carnet ajouter »"
    ]


def test_le_guide_decrit_installation_stockage_et_codes_de_sortie():
    texte = GUIDE.read_text(encoding="utf-8")
    parties = sections(texte)
    assert "python -m pip install -e ." in parties["Installation"]
    stockage = parties["Emplacement du fichier de notes"]
    for mention in ("CARNET_FICHIER", "XDG_DATA_HOME", "~/.local/share/carnet/notes.json"):
        assert mention in stockage
    codes = parties["Codes de sortie"]
    for code in ("0", "1", "2"):
        assert re.search(rf"^\| {code} \|", codes, re.MULTILINE), f"code {code} absent du tableau"
    assert "Fichier de notes illisible" in parties


# --- Lecture de la convention des exemples ------------------------------------


def test_analyse_des_blocs_bash():
    bloc = Bloc(
        "bash",
        [
            "python -m pip install -e .",
            "# ignoré : suit une commande qui n'est pas carnet",
            'CARNET_FICHIER=a.json carnet ajouter "deux mots"',
            "# Note ajoutée.",
            'carnet ajouter ""  # code de sortie : 2',
            "# usage: carnet ajouter [-h] texte",
            "carnet lister",
        ],
        "",
    )
    exemples = exemples_du_bloc(bloc)
    assert [e.arguments for e in exemples] == [["ajouter", "deux mots"], ["ajouter", ""], ["lister"]]
    assert exemples[0].environnement == {"CARNET_FICHIER": "a.json"}
    assert [e.code_attendu for e in exemples] == [0, 2, 0]
    assert [e.sortie_attendue for e in exemples] == [
        ["Note ajoutée."],
        ["usage: carnet ajouter [-h] texte"],
        [],
    ]


def test_sortie_conforme_avec_points_de_suspension():
    assert sortie_conforme(["carnet …"], ["carnet 0.1.0"])
    assert not sortie_conforme(["carnet …"], ["autre 0.1.0"])
    assert not sortie_conforme(["a"], ["a", "b"])
    assert sortie_conforme([], [])


def test_le_guide_contient_des_exemples_pour_chaque_commande():
    """Garde-fou : le rejeu ci-dessous exécute bien chaque élément de l'interface."""
    exemples = exemples_du_guide(GUIDE.read_text(encoding="utf-8"))
    premiers_mots = {e.arguments[0] if e.arguments else "" for e in exemples}
    assert set(elements_a_documenter(build_parser())) <= premiers_mots
    assert {e.code_attendu for e in exemples} == {0, 1, 2}


# --- Rejeu des exemples -------------------------------------------------------


def test_les_exemples_du_guide_renvoient_le_code_et_la_sortie_indiques(tmp_path):
    """Rejoue chaque exemple dans l'ordre, dans `tmp_path`, avec `CARNET_FICHIER` défini.

    `CARNET_FICHIER`, `HOME` et `XDG_DATA_HOME` sont dirigés sous `tmp_path` par la
    fixture automatique de `conftest.py`.
    """
    chemin = shutil.which("carnet")
    assert chemin is not None, "la commande `carnet` n'est pas installée (pip install -e .)"
    assert Path(os.environ["CARNET_FICHIER"]).parent == tmp_path
    texte = GUIDE.read_text(encoding="utf-8")
    exemples = exemples_du_guide(texte)
    assert exemples

    for exemple in exemples:
        environnement = {**os.environ, **exemple.environnement}
        resultat = subprocess.run(
            [chemin, *exemple.arguments],
            cwd=tmp_path,
            env=environnement,
            stdout=subprocess.PIPE,
            stderr=subprocess.STDOUT,
            timeout=60,
        )
        sortie = resultat.stdout.decode("utf-8").splitlines()
        assert resultat.returncode == exemple.code_attendu, (
            f"« {exemple.ligne} » : code {resultat.returncode}, "
            f"le guide indique {exemple.code_attendu}\n{sortie}"
        )
        assert sortie_conforme(exemple.sortie_attendue, sortie), (
            f"« {exemple.ligne} » : sortie {sortie}, le guide indique {exemple.sortie_attendue}"
        )

    # Le fichier montré dans la section `carnet exporter` est celui qui a été écrit.
    blocs_markdown = [
        bloc
        for bloc in lire_blocs(texte)
        if bloc.langage == "markdown" and bloc.section.startswith("carnet exporter")
    ]
    assert len(blocs_markdown) == 1
    attendu = "\n".join(blocs_markdown[0].lignes) + "\n"
    assert (tmp_path / "notes.md").read_text(encoding="utf-8") == attendu
    # Les erreurs montrées n'ont rien créé.
    assert not (tmp_path / "archives").exists()


# --- README -------------------------------------------------------------------


def test_le_readme_renvoie_vers_le_guide_par_un_lien_relatif():
    texte = README.read_text(encoding="utf-8")
    liens = re.findall(r"\]\(([^)]+)\)", texte)
    assert "docs/GUIDE.md" in liens
    assert (README.parent / "docs" / "GUIDE.md").is_file()
