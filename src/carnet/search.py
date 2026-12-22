"""Recherche des notes du carnet.

La recherche est une comparaison de sous-chaîne qui ignore la casse par
`str.casefold`, appliqué au terme et à chaque note. Les accents ne sont pas
normalisés : « cafe » ne trouve pas « café ».
"""


def search_notes(notes: list[str], terme: str) -> list[str]:
    """Renvoie les notes qui contiennent `terme`, dans l'ordre reçu.

    Fonction pure : la liste reçue n'est pas modifiée et les notes sont rendues
    telles quelles.
    """
    terme_replie = terme.casefold()
    return [note for note in notes if terme_replie in note.casefold()]
