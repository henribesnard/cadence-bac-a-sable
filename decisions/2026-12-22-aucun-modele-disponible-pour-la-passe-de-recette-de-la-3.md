# Décision — Aucun modèle disponible pour la passe de recette de la session 04 : que faire ?

| Champ | Valeur |
| --- | --- |
| Date | 22/12/2026 |
| Statut | Décidée par le porteur de projet |
| Catégorie | Incident technique |
| Projet | Carnet de notes |
| Session | 04 — Export des notes en Markdown (exporter) |
| Escalade | `01a29f49-85f3-7008-ae0e-6b9c2b57fe67` |
| Décidé par | humain:henribesnard |

## Contexte

Session 04 « Export des notes en Markdown (exporter) », 1 passe(s) lancée(s), état EN_RECETTE.
Motif : Aucun modèle disponible pour la passe de recette de la session 04 : que faire ?
Raison : aucun modèle de niveau suffisant (la recette exige au moins le niveau du développeur) : niveau 1 par défaut, jamais évalué, pour claude-sonnet-5-5, mistral-large-4-0, mistral-small-2603 ; aucun modèle distinct de ceux qui ont développé la session pour la recette (RG-02).
Complexité retenue : 1.
Modèles écartés :
- claude-opus-5-5 : a développé ou corrigé la session (RG-02)
- claude-sonnet-5-5 : niveau de recette 1 < niveau du développeur (2)
- mistral-large-4 : exclu par le porteur
- mistral-large-4-0 : niveau de recette 1 < niveau du développeur (2)
- mistral-small-2603 : niveau de recette 1 < niveau du développeur (2)

## Question

Aucun modèle disponible pour la passe de recette de la session 04 : que faire ?

## Options envisagées

- **A.** Ajouter une clé d'API ou un abonnement (autre fournisseur de préférence)
- **B.** Accepter un modèle de niveau inférieur pour cette session : claude-sonnet-5-5, mistral-large-4-0, mistral-small-2603
- **C.** Réintégrer un modèle exclu
- **D.** Laisser la session bloquée

Recommandation : Ajouter une clé d'API ou un abonnement (autre fournisseur de préférence)

## Décision

Option B : Accepter un modèle de niveau inférieur pour cette session : claude-sonnet-5-5, mistral-large-4-0, mistral-small-2603

## Conséquences

Cette décision est consignée avant toute reprise (RG-11) et injectée dans le prompt des passes suivantes de la session 04 — Export des notes en Markdown (exporter).
