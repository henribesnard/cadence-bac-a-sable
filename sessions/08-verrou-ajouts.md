---
numero: "08"
titre: Verrou du carnet pour les ajouts simultanés (retour 2)
phase: "D"
depend_de: ["07"]
environnement: CLOUD
complexite: 2
fichiers_declares:
  - src/carnet/storage.py
  - src/carnet/cli.py
  - tests/test_verrou.py
  - tests/test_storage.py
  - docs/GUIDE.md
criteres:
  1: "30 commandes `carnet ajouter \"note $i\"` lancées en parallèle en sous-processus renvoient toutes le code 0 et le carnet contient ensuite exactement 30 notes, chaque texte une seule fois ; le test répète ce scénario 4 fois et réussit les 4"
  2: "Test déterministe : pendant que le test tient un verrou exclusif `fcntl.flock` sur `.notes.json.lock`, un `carnet ajouter` lancé en sous-processus est encore en cours après 1 seconde ; une fois le verrou relâché, il renvoie le code 0 et sa note est enregistrée"
  3: "Si le verrou reste tenu au-delà du délai d'attente (10 secondes par défaut, constante de `carnet.storage`), `carnet ajouter` renvoie le code 1 avec un message en français sur la sortie d'erreur et le carnet reste identique octet pour octet"
  4: "Le fichier de verrou est `.<nom du carnet>.lock` dans le dossier du carnet, créé au besoin et jamais supprimé ; le format JSON du carnet est inchangé et les tests de `tests/test_storage.py` existants passent sans être supprimés ni désactivés"
  5: "`carnet lister`, `carnet chercher` et `carnet exporter` renvoient le code 0 pendant que le test tient le verrou (les lectures ne le prennent pas)"
  6: "Si le fichier de verrou ne peut pas être créé ou ouvert, `carnet ajouter` renvoie le code 1 avec un message en français et n'écrit aucune note"
  7: "La lecture-modification-écriture sous verrou est une fonction publique de `carnet.storage`, avec une docstring, que `add_note` utilise et que la session 09 réutilisera"
  8: "Un test pytest reproduit le retour 2 ; le rapport montre qu'il échoue sur le code de `9274fc8` et passe après le correctif (le test déterministe du critère 2 échoue de façon certaine sur `9274fc8`)"
  9: "Chaque critère de 1 à 7 est couvert par au moins un test pytest ; CI verte avec l'artefact `junit`"
  10: "Rapport `rapports/08-verrou-ajouts.md` poussé, rédigé d'après `rapports/MODELE.md`"
recette: sessions/08-verrou-ajouts.recette.md
---

# Session 08 — Verrou du carnet pour les ajouts simultanés (retour 2)

## Objectif

Corriger le **retour 2** de `spec/retours-01.md` (défaut majeur, constaté sur `9274fc8`) :
30 `carnet ajouter` lancés en parallèle ne laissent que 23 à 28 notes, chaque commande
renvoyant le code 0. Cause : `storage.add_note` relit, modifie et réécrit le carnet sans
verrou. Attendu du retour : « 30 notes conservées, ou une erreur signalée ».

Choix retenu (critique v2, hypothèse Q17) : **attente** de son tour, avec un délai maximal.

## Périmètre

- `src/carnet/storage.py` :
  - fichier de verrou voisin du carnet : `notes_path().parent / f".{notes_path().name}.lock"`,
    ouvert en `os.O_RDWR | os.O_CREAT` (droits `0o666` moins le `umask`), jamais supprimé
    (le supprimer ouvrirait une course entre deux processus) ; le dossier du carnet est créé
    avant, comme aujourd'hui pour l'écriture ;
  - verrou exclusif `fcntl.flock(fd, fcntl.LOCK_EX | fcntl.LOCK_NB)` retenté à intervalle
    court jusqu'au délai (constante de module, 10 secondes) ; au-delà, `StorageError`
    avec un message en français ;
  - une fonction publique documentée (nom au choix de la session, par exemple
    `update_notes(transform)` ou un gestionnaire de contexte) qui prend le verrou, relit le
    carnet, applique la modification, écrit par `_write_notes` (déjà atomique) et relâche
    le verrou, y compris en cas d'erreur ; `add_note` l'utilise.
- `src/carnet/cli.py` : seulement si le message d'erreur l'exige (`run_ajouter` attrape
  déjà `StorageError`).
- `tests/test_verrou.py` : scénario parallèle du retour (critère 1), test déterministe
  (critère 2), délai dépassé avec la constante réduite par `monkeypatch` dans un appel
  en processus de `carnet.cli.main` (critère 3 ; un test vérifie aussi que la valeur par
  défaut vaut 10), lectures non bloquées (critère 5), verrou impossible à ouvrir
  (critère 6 ; par exemple un dossier créé à la place de `.notes.json.lock`, cas qui ne
  dépend pas des droits de l'utilisateur, contrairement à un dossier en lecture seule). Les sous-processus reçoivent `CARNET_FICHIER` sous `tmp_path` et ont un
  `timeout`.
- `tests/test_storage.py` : adaptation seulement si nécessaire, sans suppression.
- `docs/GUIDE.md`, section « Emplacement du fichier de notes » : mentionner le fichier
  `.notes.json.lock` et l'attente de 10 secondes au plus (texte, sans exemple exécuté).

## Hors périmètre

- Windows (`fcntl` n'existe que sur POSIX) : cité en suite du plan.
- Verrou pour les lectures : l'écriture est atomique, un lecteur voit l'ancien ou le
  nouveau contenu.
- `carnet supprimer` (session 09, qui réutilisera la fonction du critère 7).
- Carnet sur un système de fichiers réseau où `flock` n'est pas fiable : non traité.

## Notes

- `fcntl.flock` verrouille une description de fichier ouverte : deux `open` distincts dans
  le même processus se bloquent l'un l'autre, ce qui permet au test de tenir le verrou
  pendant qu'un sous-processus attend.
- Le scénario parallèle du critère 1 seul peut passer par chance sur `9274fc8` ; c'est le
  test déterministe du critère 2 qui prouve la reproduction (critère 8).
