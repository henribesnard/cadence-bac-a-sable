# Décision — Le critère 4 impose .notes.json.lock dans le dossier du carnet, mais tests/test_exporter.py:715 (session 07) exige que ce dossier contienne exactement ailleurs, lien.md et notes.json. Ce fichier n'est pas autorisé pour la session 08, donc la CI reste rouge. Comment débloquer ?

| Champ | Valeur |
| --- | --- |
| Date | 23/12/2026 |
| Statut | Décidée par le porteur de projet |
| Catégorie | Décision produit |
| Projet | Carnet de notes |
| Session | 08 — Verrou du carnet pour les ajouts simultanés (retour 2) |
| Escalade | `01a2a27b-6055-7006-9f29-b6efa687edae` |
| Décidé par | humain:henribesnard |

## Contexte

Session 08 « Verrou du carnet pour les ajouts simultanés (retour 2) », 1 passe(s) lancée(s), état EN_DEVELOPPEMENT.
Motif : Le critère 4 impose .notes.json.lock dans le dossier du carnet, mais tests/test_exporter.py:715 (session 07) exige que ce dossier contienne exactement ailleurs, lien.md et notes.json. Ce fichier n'est pas autorisé pour la session 08, donc la CI reste rouge. Comment débloquer ?
Options proposées par l'agent : votre réponse lui est transmise telle quelle et la session reprend. L'Orchestrateur n'en exécute aucune lui-même.

## Question

Le critère 4 impose .notes.json.lock dans le dossier du carnet, mais tests/test_exporter.py:715 (session 07) exige que ce dossier contienne exactement ailleurs, lien.md et notes.json. Ce fichier n'est pas autorisé pour la session 08, donc la CI reste rouge. Comment débloquer ?

## Options envisagées

- **A.** Ajouter tests/test_exporter.py aux fichiers de la session 08 pour une correction d'une ligne (ajouter .notes.json.lock à la liste attendue) : CI verte, l'intention du test (aucun reste de l'export) est gardée
- **B.** Poser vous-même cette ligne sur la branche : même résultat, sans nouvelle passe de développement
- **C.** Placer le verrou hors du dossier du carnet : le test de la session 07 passe tel quel, mais cela contredit le critère 4 et la spécification de la session

Recommandation : Option 1 ou 2 : le correctif d'une ligne est dans rapports/08-verrou-ajouts.md, section « Problèmes rencontrés ».

## Décision

Aucune des trois options. Le test a été adapté directement sur main, commit NUMÉRO : il ignore le fichier .notes.json.lock. Fusionne origin/main dans la branche de la session, ne modifie pas tests/test_exporter.py, garde ton travail tel quel, relance toute la suite de tests, puis pousse et termine la session.

## Conséquences

Cette décision est consignée avant toute reprise (RG-11) et injectée dans le prompt des passes suivantes de la session 08 — Verrou du carnet pour les ajouts simultanés (retour 2).
