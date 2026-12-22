# Règles pour tout agent travaillant sur Carnet de notes

Ce fichier est l'unique fichier de règles du dépôt. Tout agent, quel que soit l'outil ou le modèle, le lit en premier et le respecte. Le dépôt est piloté par un orchestrateur : chaque passe reçoit un ordre précis, et ce fichier en fixe le cadre commun.

## Avant de commencer

1. Synchronise la branche indiquée par l'ordre de passe.
2. Lis le fichier de session qu'on t'a confié (`sessions/NN-nom.md`, ou `sessions/NN-nom.recette.md` pour une recette). C'est ton seul périmètre. Les sections de la spécification (`spec/`) qu'il cite font foi pour le fond.
3. Lis les décisions du porteur de projet déjà prises (`decisions/`) qui concernent ta session.
4. S'il te manque une variable, un accès réseau ou une décision, arrête-toi et déclare-le dans ton compte rendu, sans rien inventer.

## Règles de travail

- **Périmètre** : ne fais que ce que décrit ta session. Le reste va dans « Suites proposées » de la pull request.
- **Langue** : documentation, messages de commit, pull requests et textes visibles en français. Identifiants de code en anglais, sauf les termes métier du projet.
- **Secrets** : jamais de valeur de secret dans le dépôt, les journaux, les pull requests ou les commentaires. Seuls les noms de variables apparaissent (`.env.example`).
- **Dépôt public** : le dépôt est public sur GitHub. Aucun détail sensible d'infrastructure (nom d'hôte, adresse IP, configuration d'accès, faille constatée).
- **Ne rien inventer** : versions de bibliothèques, options de ligne de commande, champs d'API et conditions des fournisseurs se vérifient à la source. Ce qui n'a pas pu être vérifié est marqué `non vérifié` et listé dans la pull request et le compte rendu.
- **Tests** : tout code livré est couvert par des tests automatisés exécutés en intégration continue. On ne désactive, n'ignore ni ne supprime jamais un test pour obtenir une intégration continue verte.
- **Fichiers réservés** : le plan (`sessions/`, `ROADMAP.md`) et le journal sont tenus par l'orchestrateur. Une passe ne les modifie jamais, ni les fichiers d'une autre session.
- **Historique** : pas de réécriture d'historique ni de poussée forcée sur une branche partagée.
- **Intégration continue** : la CI du dépôt publie les rapports JUnit de tous ses tests dans un artefact nommé `junit` (par exemple `pytest --junitxml=junit/tests.xml`, puis l'action officielle `actions/upload-artifact` avec `name: junit`). L'orchestrateur compte les tests avant et après chaque passe à partir de cet artefact : sans lui, la passe est refusée (RG-08).
- **Fichiers de CI** : les identités des agents n'ont pas le droit d'écrire sous `.github/workflows/` (GitHub refuse la poussée sans la permission `workflows`). Si ta session exige de créer ou de modifier la CI, ne contourne pas le refus : déclare un besoin humain de catégorie `SECRET_OU_ACCES` qui dit quel fichier poser et pourquoi.

## Règles propres au Carnet de notes

- **Pile** : Python 3.12, paquet `carnet` en disposition `src/` (`src/carnet/`), commande `carnet` déclarée dans `pyproject.toml`, tests pytest sous `tests/`. Aucune dépendance d'exécution hors bibliothèque standard ; aucun accès réseau ni service externe.
- **CI existante** : `.github/workflows/ci.yml`, posé par le porteur, installe `pip install -e ".[dev]"`, lance `python -m pytest --junitxml=rapports-junit/pytest.xml` et publie l'artefact `junit`. Une session livre du code et des tests qu'elle exécute ; elle ne touche pas à ce fichier.
- **Isolation des tests** : aucun test ne lit ni n'écrit le carnet réel de l'utilisateur. Les tests fixent `CARNET_FICHIER` (et, au besoin, `HOME` et `XDG_DATA_HOME`) vers un répertoire temporaire `tmp_path`.
- **Interface** : sous-commandes et messages en français (`ajouter`, `lister`, `chercher`, `exporter`). Messages d'erreur sur la sortie d'erreur ; code 0 en cas de succès, 1 pour une erreur d'exécution, 2 pour un usage incorrect.
- **Version** : écrite une seule fois, dans `pyproject.toml`, et lue par `importlib.metadata.version("carnet")`.
- **Guide** : toute sous-commande ajoutée ou modifiée est décrite avec un exemple dans `docs/GUIDE.md` ; un test le vérifie à partir de l'analyseur d'arguments.

## Fin de passe

- **Rapport** : écris le rapport de la passe d'après `rapports/MODELE.md` (`rapports/NN-nom.md` pour un développement ou une correction, `rapports/NN-nom.recette.md` pour une recette) et pousse-le, même si la passe est bloquée.
- **Développement et correction** : pull request préfixée par `[S-NN]`, critères d'acceptation vérifiés un par un. Ne fusionne jamais.
- **Recette** : tu n'as pas développé la session et tu ne modifies pas son code ; tu ne pousses que ton rapport. Tu rends un verdict : `VALIDÉE`, `VALIDÉE AVEC RÉSERVES` ou `REFUSÉE`.
- **Compte rendu structuré** : chaque passe se termine par un bloc JSON entre les marqueurs `<!-- orchestrateur:compte-rendu -->` et `<!-- /orchestrateur:compte-rendu -->`, dans ta réponse finale et en commentaire de la pull request. Son format exact est rappelé dans l'ordre de passe. Un bloc absent ou invalide fait échouer la passe.
