# Décision — Q2 — Qu'est-ce qu'une note, et comment la relit-on pour satisfaire le critère d'E2 (« relue à l'identique ») ?

| Champ | Valeur |
| --- | --- |
| Date | 22/12/2026 |
| Statut | Décidée par le porteur de projet |
| Catégorie | Décision produit |
| Projet | Carnet de notes |
| Session | projet entier |
| Escalade | `01a29e66-0788-7009-ab7f-125bc5d573a3` |
| Décidé par | humain:henribesnard |

## Contexte

Question bloquante du planificateur sur la spécification.

## Question

Q2 — Qu'est-ce qu'une note, et comment la relit-on pour satisfaire le critère d'E2 (« relue à l'identique ») ?

## Options envisagées

- **A.** Texte libre seul, saisi en argument (`carnet ajouter "texte"`), avec une commande `carnet lister` ajoutée à E2 pour relire : périmètre minimal, une commande de plus à documenter dans E5.
- **B.** Texte libre avec date de création et identifiant, relu par `carnet lister` : export et recherche plus riches, format de stockage plus engageant et tests dépendant de l'horloge.
- **C.** Texte libre seul, sans nouvelle commande : la relecture passe par `carnet chercher` ou par la lecture du fichier de stockage : aucune commande ajoutée, mais E2 devient dépendant d'E3 ou du format interne.

Recommandation : Option 1 : texte libre seul (UTF-8, multiligne via l'entrée standard si l'argument est absent) et commande `carnet lister` intégrée à E2 ; c'est le plus petit périmètre qui rend le critère vérifiable.

## Décision

Option A : Texte libre seul, saisi en argument (`carnet ajouter "texte"`), avec une commande `carnet lister` ajoutée à E2 pour relire : périmètre minimal, une commande de plus à documenter dans E5.

## Conséquences

Cette décision est consignée avant toute reprise (RG-11) et injectée dans le prompt des passes suivantes du projet.
