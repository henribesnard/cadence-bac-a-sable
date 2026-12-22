"""Export des notes du carnet en Markdown.

Format produit :

    # Carnet de notes

    ## Note 1

    texte exact de la première note

    ## Note 2

    texte exact de la deuxième note

Le texte de chaque note est recopié sans échappement ni `strip`. Le document se
termine par un saut de ligne ; un carnet vide ne donne que le titre.
"""

TITLE = "# Carnet de notes"


def render_markdown(notes: list[str]) -> str:
    """Renvoie le document Markdown des notes, dans l'ordre reçu.

    Fonction pure : la liste reçue n'est pas modifiée.
    """
    sections = "".join(
        f"\n## Note {numero}\n\n{texte}\n" for numero, texte in enumerate(notes, start=1)
    )
    return f"{TITLE}\n{sections}"
