# Décision — Le conteneur n'a ni gh ni jeton d'API GitHub (GET /user : 403) : la PR en brouillon [S-05] n'a pas pu être ouverte, la CI (déclenchée sur pull_request) n'a pas tourné et le compte rendu n'a pas pu être posté en commentaire. Qui ouvre la PR ?

| Champ | Valeur |
| --- | --- |
| Date | 22/12/2026 |
| Statut | Décidée par le porteur de projet |
| Catégorie | Secret ou accès |
| Projet | Carnet de notes |
| Session | 05 — Guide utilisateur du carnet |
| Escalade | `01a29f54-a140-7006-b159-f0ecd48c75e0` |
| Décidé par | humain:henribesnard |

## Contexte

Session 05 « Guide utilisateur du carnet », 1 passe(s) lancée(s), état EN_DEVELOPPEMENT.
Motif : Le conteneur n'a ni gh ni jeton d'API GitHub (GET /user : 403) : la PR en brouillon [S-05] n'a pas pu être ouverte, la CI (déclenchée sur pull_request) n'a pas tourné et le compte rendu n'a pas pu être posté en commentaire. Qui ouvre la PR ?

## Question

Le conteneur n'a ni gh ni jeton d'API GitHub (GET /user : 403) : la PR en brouillon [S-05] n'a pas pu être ouverte, la CI (déclenchée sur pull_request) n'a pas tourné et le compte rendu n'a pas pu être posté en commentaire. Qui ouvre la PR ?

## Options envisagées

- **A.** L'orchestrateur ou le porteur ouvre la PR brouillon depuis session/05-guide-utilisateur-du-carnet et y poste ce compte rendu : la CI tourne et le critère C6 peut être vérifié sans nouvelle passe de développement
- **B.** Donner à la prochaine passe un accès à l'API GitHub (jeton de l'identité des agents) : l'agent ouvre lui-même la PR et lit la CI, au prix d'une passe de plus
- **C.** Ajouter un déclencheur push sur les branches session/* dans .github/workflows/ci.yml (fichier du porteur) : la CI tournerait sans PR, mais la PR resterait à ouvrir

Recommandation : Option 1 : ouvrir la PR depuis la branche déjà poussée ; le code et le rapport sont complets et 167 tests passent en local.

## Décision

Option B : Donner à la prochaine passe un accès à l'API GitHub (jeton de l'identité des agents) : l'agent ouvre lui-même la PR et lit la CI, au prix d'une passe de plus

## Conséquences

Cette décision est consignée avant toute reprise (RG-11) et injectée dans le prompt des passes suivantes de la session 05 — Guide utilisateur du carnet.
