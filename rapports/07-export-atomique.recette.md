# Rapport de recette — Session 07 — Écriture atomique de l'export (retour 3)

## État à la fin de la session

terminée — verdict **VALIDÉE AVEC RÉSERVES** (aucun critère bloquant en échec, aucun
défaut bloquant ; deux réserves mineures listées en défauts).

## Ce qui a été fait

Recette menée depuis un clone propre de la branche
`session/07-ecriture-atomique-de-l-export-retour-3` (tête `0eacc6f`), sous Python
3.12.16 et Linux, en rejouant l'installation de la checklist
(`python3.12 -m venv` + `pip install -e ".[dev]"`) puis toute la checklist de
`sessions/07-export-atomique.recette.md`, complétée d'essais hors checklist
(pertes/corruption de données, exécutions simultanées, écriture interrompue par
`SIGKILL`, entrées inattendues, et chacun des risques déclarés N1 à N6).

## Critères d'acceptation

| Critère | Atteint | Preuve (commande, test, résultat) |
| --- | --- | --- |
| 1 | oui | `( ulimit -f 4 ; carnet exporter export.md )` avec 2000 notes : message français sur stderr, `code=1`, `cmp export.md avant.md` → `intact`. `python -m pytest tests/test_exporter.py -k retour_3` : 1 passed (sous-processus `RLIMIT_FSIZE` réel + échec simulé `ENOSPC` mi-écriture) |
| 2 | oui | `ls -A "$RECETTE"` après échec : seulement `avant.md export.md notes.json`, aucun `.tmp` ; `( ulimit -f 4 ; carnet exporter neuf.md )` → `code=1`, `neuf.md` inexistant. Les tests comparent `os.listdir` avant/après |
| 3 | oui | `(umask 022; carnet exporter ok.md)` → `stat -c %a` = `644` ; `(umask 077; …)` → `600` ; contenu de `ok.md`, `prive.md`, `cible.md` identique octet pour octet à `render_markdown(notes)` (vérifié en Python, 149804 octets) |
| 4 | oui | `ln -s cible.md lien.md ; carnet exporter lien.md` → `code=0`, `test -L lien.md` vrai, `head -1 cible.md` = `# Carnet de notes` ; lien relatif vers cible absente : le lien est conservé et la cible créée avec l'export |
| 5 | oui | `carnet exporter dossier.md` → `code=1` (message français) ; `timeout 10 carnet exporter tube.md` → `code=1` (pas 124), le tube reste un tube ; `dossier.md/` et `.` refusés aussi, `code=1` |
| 6 | oui | `python -m pytest -q` : **199 passed, 0 skipped** (183 tests sur `origin/main`) ; `git diff origin/main...HEAD -- tests/ | grep -E '^-.*def test'` : aucune suppression ; le seul `skipif` ajouté est `sys.platform == "win32"` (justifié par la session, exécuté sur Linux/CI) |
| 7 | oui | Test `test_retour_3_ecriture_interrompue_garde_l_ancien_contenu` avec `PYTHONPATH` pointant sur un worktree de `9274fc8` : **1 failed** (`AssertionError` : destination modifiée) ; sur la branche : **1 passed** |
| 8 | oui | `docs/GUIDE.md` ligne 137, section `carnet exporter` : « Un fichier existant est remplacé entièrement, ou laissé intact en cas d'erreur » ; `python -m pytest tests/test_guide.py` : vert (80 tests avec `test_exporter.py`) |
| 9 | oui | `python -m pytest --junitxml=rapports-junit/pytest.xml` : `tests="199" failures="0" skipped="0"` (183 sur `main`) ; CI du commit `0eacc6f` via l'API GitHub : check-run `tests` **success** (run 51306896405), artefact **`junit`** présent |
| 10 | oui | `rapports/07-export-atomique.md` présent sur la branche, structuré d'après `rapports/MODELE.md` |

Périmètre (point 14 de la checklist) : `git diff --name-only origin/main...HEAD` ne
contient que `src/carnet/cli.py`, `src/carnet/export.py`, `tests/test_exporter.py`,
`docs/GUIDE.md` (fichiers déclarés) et `rapports/07-export-atomique.md`.

## Écarts par rapport au prompt de session

Aucun écart constaté. Les écarts déclarés par le développeur (simulation déplacée sur
`os.open` dans un test existant sans changer son nom ni ses assertions ; remplissage
direct du carnet à 2000 notes dans les tests) sont expliqués dans son rapport et ne
touchent aucun critère.

## Essais hors checklist

- **N1 (droits/liens d'un fichier remplacé)** : fichier à `600` + lien physique,
  exporté sous `umask 022` → nouveau fichier en `644`, nouvel inode, le lien dur garde
  l'ancien contenu. Confirmé, conforme au périmètre (hors périmètre déclaré, et le
  critère 3 exige justement les droits d'une création ordinaire).
- **N2 (dossier non inscriptible, fichier inscriptible)** : dossier `r-xr-xr-x`
  contenant `dest.md` en `rw-r--r--` → `code=1`, « Permission denied », destination
  intacte, aucun reste. Risque confirmé (voir défauts).
- **N3 (pas de fsync du dossier)** : confirmé par lecture de `src/carnet/export.py`
  (`os.fsync` seulement sur le descripteur du temporaire, pas sur le dossier après
  `os.replace`). Non testable sans coupure de courant.
- **N4 (`/dev/stdout`, `/dev/null`)** : refusés, `code=1`, message français. Conforme
  au périmètre déclaré.
- **N5 (langue du strerror)** : sous `LANG=C.UTF-8`, « File too large » en anglais ;
  la partie système du message suit la locale du système, le préfixe reste en français.
- **N6 (Windows)** : non testé (conteneur et CI sous Linux).
- **Exécutions simultanées** : 20 `carnet exporter concur.md` en parallèle → 20 code 0,
  fichier final identique à `render_markdown`, aucun `.tmp` restant.
- **SIGKILL en pleine écriture** : 60 essais (carnet de 200 000 notes, `kill -9` à délai
  aléatoire) → la destination n'est **jamais** tronquée (ancien contenu ou export
  complet), mais 11 essais sur 60 laissent un fichier temporaire caché
  `.kill.md.<aléa>.tmp` (voir défauts).
- **Boucle de liens symboliques** → `code=1` (« Too many levels of symbolic links »),
  aucun reste.
- **Entrées inattendues** : nom avec accents et espaces → export OK ; nom de 300
  caractères → `code=1` « File name too long », rien créé ; dossier parent inexistant ou
  étant un fichier → `code=1` ; `dossier.md/` et `.` → `code=1` ; chemin vide → `code=2` ;
  carnet vide → export de 18 octets (titre seul) ; carnet corrompu → `code=1`,
  destination intacte, aucun reste ; fichier de 5 Mo remplacé par un export de 37 o →
  exactement 37 o (troncature complète) ; notes avec accents, emoji, sauts de ligne →
  export identique à `render_markdown`.
- **Non-régression session 06 à la main** : export vers le carnet refusé (`code=1`)
  par chemin relatif, absolu, lien symbolique et lien physique vers le fichier du
  carnet.

## Défauts

| Titre | Étapes | Attendu | Obtenu | Gravité |
| --- | --- | --- | --- | --- |
| Export refusé vers un fichier inscriptible dans un dossier non inscriptible (N2) | `chmod 555 dossier` ; `chmod 644 dossier/dest.md` ; `carnet exporter dossier/dest.md` | Avant la session, l'écriture directe dans le fichier aurait réussi ; au pire un refus documenté | `code=1` « Permission denied » : le temporaire ne peut pas être créé dans le dossier ; destination intacte | mineur |
| Fichier temporaire caché restant après `SIGKILL` en pleine écriture | carnet de 200 000 notes ; `carnet exporter kill.md` puis `kill -9` à délai aléatoire (60 essais) | Aucun reste (critère 2 ne couvre que l'échec `OSError`, mais un reste est gênant) | Destination jamais corrompue, mais 11/60 essais laissent `.<nom>.<aléa>.tmp` | mineur |

## Non vérifié / hypothèses

- N3 : la durabilité du renommage après coupure de courant (pas de fsync du dossier)
  n'est pas testable dans ce conteneur ; confirmé par lecture du code uniquement.
- N6 : le comportement sous Windows (`O_BINARY`, `os.replace` sur fichier ouvert ailleurs)
  n'a pas pu être vérifié (conteneur et CI sous Linux).
- Les journaux de jobs et le contenu de l'artefact `junit` de la CI sont sur un domaine
  non joignable ; le statut du check-run et la présence de l'artefact `junit` ont été
  lus via l'API GitHub (`check-runs` du commit `0eacc6f`, run 51306896405).
- La décision citée dans l'ordre de passe (`decisions/2026-12-23-…recette-de-la.md`)
  existe sur `main` (commit `f1c65c4`), pas sur la branche de session ; elle porte sur le
  choix du modèle de la passe de recette (option C) et n'a aucun impact sur les
  vérifications ci-dessus.

## Problèmes rencontrés

- Aucun. L'installation (`venv` + `pip install -e ".[dev]"`) et les 199 tests ont
  abouti du premier coup.

## Prochaine étape

Session 08 (verrou, ajouts concurrents). Les deux réserves mineures ci-dessus peuvent
être traitées en « Suites proposées » de la PR #11 : création du temporaire ailleurs
quand le dossier n'est pas inscriptible (ou documentation du refus), et nettoyage
des restes `.tmp` au démarrage d'un export vers la même cible.
