# Décision — Le conteneur n'a ni gh ni jeton d'API GitHub (GET /user : 403) : la PR [PLAN] Carnet de notes n'a pas pu être ouverte depuis la branche plan/v2 déjà poussée, ni le compte rendu posté en commentaire. Qui ouvre la PR ?

| Champ | Valeur |
| --- | --- |
| Date | 23/12/2026 |
| Statut | Décidée par le porteur de projet |
| Catégorie | Décision produit |
| Projet | Carnet de notes |
| Session | projet entier |
| Escalade | `01a2a220-cea8-700c-8d66-4ec17f1bd078` |
| Décidé par | humain:henribesnard |

## Contexte

Le planificateur s'est déclaré bloqué.

## Question

Le conteneur n'a ni gh ni jeton d'API GitHub (GET /user : 403) : la PR [PLAN] Carnet de notes n'a pas pu être ouverte depuis la branche plan/v2 déjà poussée, ni le compte rendu posté en commentaire. Qui ouvre la PR ?

## Options envisagées

- **A.** L'orchestrateur ou le porteur ouvre la PR depuis plan/v2 avec le titre et le corps proposés dans la réponse et y poste ce compte rendu : le plan peut être relu tout de suite, sans nouvelle passe
- **B.** Donner un jeton d'API à une nouvelle passe de planification qui ouvrira la PR : une passe de plus, sans changement du plan

Recommandation : L'orchestrateur ou le porteur ouvre la PR depuis plan/v2 : le plan est complet et poussé (680d03f)

## Décision

Option B : Donner un jeton d'API à une nouvelle passe de planification qui ouvrira la PR : une passe de plus, sans changement du plan — Aucun jeton n'est à donner : l'accès GitHub est déjà posé pour git et curl. N'utilise pas https://api.github.com/user, il répond 403 même quand tout va bien. Vérifie plutôt https://api.github.com/repos/henribesnard/cadence-bac-a-sable, qui doit répondre 200. Le plan poussé sur plan/v2 (680d03f) est complet : ne le réécris pas. Ouvre seulement la pull request de plan/v2 vers main, avec curl -X POST sur https://api.github.com/repos/henribesnard/cadence-bac-a-sable/pulls (champs title, head, base et body) et le titre demandé par ta consigne. Si une PR existe déjà pour cette branche, garde-la. Poste ensuite ton compte rendu en commentaire avec curl -X POST sur https://api.github.com/repos/henribesnard/cadence-bac-a-sable/issues/NUMERO/comments (champ body), où NUMERO est le numéro de la PR.

## Conséquences

Cette décision est consignée avant toute reprise (RG-11) et injectée dans le prompt des passes suivantes du projet.
