# Décision — Q12 — Retour 4 : le numéro affiché par `carnet lister` et attendu par `carnet supprimer` est-il une position ou un identifiant stable ?

| Champ | Valeur |
| --- | --- |
| Date | 23/12/2026 |
| Statut | Décidée par le porteur de projet |
| Catégorie | Décision produit |
| Projet | Carnet de notes |
| Session | projet entier |
| Escalade | `01a2a1fa-49a0-7006-8135-d88a597e2aad` |
| Décidé par | humain:henribesnard |

## Contexte

Question bloquante du planificateur sur la spécification.

## Question

Q12 — Retour 4 : le numéro affiché par `carnet lister` et attendu par `carnet supprimer` est-il une position ou un identifiant stable ?

## Options envisagées

- **A.** Position dans l'ordre de saisie (1 à N), recalculée après chaque suppression : aucun changement du format de stockage ni migration, numéros identiques aux sections `## Note N` de l'export ; mais après `supprimer 2`, l'ancienne note 3 devient la note 2.
- **B.** Identifiant stable, attribué à l'ajout et jamais réutilisé : un numéro désigne toujours la même note ; mais le format JSON gagne un champ, les carnets v0.1.0 sont migrés à la première écriture (session plus lourde, choix difficile à défaire) et l'export doit choisir quel numéro afficher.

Recommandation : Position dans l'ordre de saisie : périmètre minimal, aucune migration, cohérente avec l'export ; l'identifiant stable reste une suite possible.

## Décision

Option A : Position dans l'ordre de saisie (1 à N), recalculée après chaque suppression : aucun changement du format de stockage ni migration, numéros identiques aux sections `## Note N` de l'export ; mais après `supprimer 2`, l'ancienne note 3 devient la note 2.

## Conséquences

Cette décision est consignée avant toute reprise (RG-11) et injectée dans le prompt des passes suivantes du projet.
