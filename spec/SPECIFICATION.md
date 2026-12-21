# Spécification — Carnet de notes

Application en ligne de commande qui tient un carnet de notes personnelles. C'est le projet
jouet du pilote réel de Cadence (session 26) : cinq exigences courtes, menées de la
spécification à la livraison par de vrais agents.

## Contraintes techniques

- Python 3.12, paquet installable, commande `carnet` ; tests automatisés avec pytest.
- Intégration continue GitHub Actions sur chaque pull request et sur `main` : elle exécute
  les tests et publie leurs rapports JUnit XML dans un artefact nommé exactement `junit`
  (l'orchestrateur y lit le nombre de tests).
- Aucune dépendance réseau ni service externe ; les notes sont stockées dans un fichier
  local.

## E1 — Socle du carnet
Critère : la commande `carnet --version` affiche la version du carnet

## E2 — Saisie des notes
Dépend de : E1
Critère : une note saisie avec `carnet ajouter` est relue à l'identique

## E3 — Recherche des notes
Dépend de : E1
Critère : `carnet chercher` rend les notes qui contiennent le mot cherché

## E4 — Export des notes
Dépend de : E2, E3
Critère : `carnet exporter` écrit un fichier Markdown avec toutes les notes

## E5 — Guide utilisateur
Dépend de : E1
Critère : le guide décrit chaque commande avec un exemple
