---
numero: "07"
titre: Écriture atomique de l'export (retour 3)
phase: "D"
depend_de: ["06"]
environnement: CLOUD
complexite: 2
fichiers_declares:
  - src/carnet/cli.py
  - src/carnet/export.py
  - tests/test_exporter.py
  - docs/GUIDE.md
criteres:
  1: "Quand l'écriture de l'export échoue en cours de route (écriture simulée en échec, ou limite `resource.setrlimit(resource.RLIMIT_FSIZE, ...)` dans un sous-processus), `carnet exporter` renvoie le code 1 avec un message en français sur la sortie d'erreur et la destination existante garde son ancien contenu octet pour octet"
  2: "Après un tel échec, le dossier de la destination contient exactement les mêmes noms qu'avant (`os.listdir` comparé) : aucun fichier temporaire ni fichier partiel ne reste, et une destination absente n'est pas créée"
  3: "Un export réussi produit un fichier identique à `render_markdown` des notes, avec les droits d'une création ordinaire : `0o644` sous `umask 022` et `0o600` sous `umask 077`"
  4: "Une destination qui est un lien symbolique vers un fichier ordinaire reste un lien symbolique (`os.path.islink` renvoie vrai) et sa cible contient l'export"
  5: "Une destination existante qui n'est pas un fichier ordinaire (dossier, tube nommé créé par `os.mkfifo`) est refusée avec le code 1 et un message en français, sans blocage (le test termine en moins de 10 secondes) et sans rien modifier"
  6: "Les critères 1 à 5 de la session 04 et 1 à 4 de la session 06 restent vrais ; aucun test existant n'est supprimé, désactivé ou marqué `skip`"
  7: "Un test pytest reproduit le retour 3 (destination pré-remplie, écriture interrompue) ; le rapport montre qu'il échoue sur le code de `9274fc8` et passe après le correctif"
  8: "La section `carnet exporter` de `docs/GUIDE.md` dit qu'un fichier existant est remplacé entièrement ou laissé intact en cas d'erreur ; `tests/test_guide.py` passe"
  9: "Chaque critère de 1 à 5 est couvert par au moins un test pytest ; CI verte avec l'artefact `junit`"
  10: "Rapport `rapports/07-export-atomique.md` poussé, rédigé d'après `rapports/MODELE.md`"
recette: sessions/07-export-atomique.recette.md
---

# Session 07 — Écriture atomique de l'export (retour 3)

## Objectif

Corriger le **retour 3** de `spec/retours-01.md` (défaut mineur, constaté sur `9274fc8`) :
l'export écrit directement dans la destination (`Path.write_bytes`) ; une interruption
(`ulimit -f 4`) laisse un fichier tronqué et détruit l'ancien contenu. Attendu du retour :
« soit l'ancien contenu de la destination, soit l'export complet (écriture par fichier
temporaire + renommage, comme le stockage) ».

## Périmètre

Comportement retenu (critique v2, hypothèse Q18) :

- la destination est résolue (`Path.resolve`, liens symboliques suivis) ; le fichier
  temporaire est créé **dans le dossier de la cible résolue**, sous un nom caché
  (par exemple `.<nom>.<aléa>.tmp`), puis renommé sur la cible par `os.replace` ; un lien
  symbolique est donc conservé et sa cible remplacée ;
- droits d'une création ordinaire : `0o666` moins le `umask` courant (attention :
  `tempfile.mkstemp` crée en `0o600`, il faut donc soit ouvrir le temporaire avec
  `os.open(..., O_CREAT | O_EXCL | O_WRONLY, 0o666)`, soit corriger les droits par
  `os.chmod` d'après le `umask`) ;
- écriture complète, `flush` et `os.fsync` avant le renommage ; en cas d'erreur
  (`OSError`, dont `EFBIG` levée sous `RLIMIT_FSIZE` quand `SIGXFSZ` est ignoré), le
  temporaire est supprimé et l'erreur rapportée par `report_error` (code 1) ;
- une destination existante qui n'est pas un fichier ordinaire (`stat.S_ISREG` faux après
  résolution) est refusée avant toute ouverture, ce qui évite de bloquer sur un tube nommé ;
- le refus de la session 06 (destination = carnet) reste vérifié avant tout.

Le code peut vivre dans `src/carnet/cli.py` ou dans une fonction de `src/carnet/export.py`.
`src/carnet/storage.py` n'est pas modifié (la session 08 le modifie) : ne pas factoriser
avec `storage._write_notes` dans cette session.

Tests à écrire dans `tests/test_exporter.py` :

- échec simulé : `monkeypatch` d'une écriture qui lève `OSError` après avoir écrit une
  partie du contenu ;
- échec réel : sous-processus `python -c` qui fixe `resource.setrlimit(RLIMIT_FSIZE, ...)`
  avant d'appeler `carnet.cli.main` (CPython 3.12 ignore déjà `SIGXFSZ` au démarrage :
  `signal.getsignal(signal.SIGXFSZ)` renvoie `SIG_IGN`, d'où le code 1 constaté par le
  retour ; le réaffirmer dans le sous-processus ne coûte rien), sur un carnet dont l'export dépasse la limite (par exemple 2000
  notes, comme le retour) ;
- droits sous deux `umask` (`os.umask` fixé puis restauré dans le test) ;
- lien symbolique, dossier, tube nommé.

## Hors périmètre

- Verrou du carnet (session 08), `supprimer` et numérotation (session 09).
- Conservation des liens physiques, du propriétaire ou des droits d'un fichier remplacé :
  le renommage crée un nouveau fichier (contradiction signalée par la critique v2).
- Destination spéciale `/dev/stdout` ou `-` : elle est désormais refusée (fichier non
  ordinaire) ; un export vers la sortie standard est une suite possible.

## Notes

`RLIMIT_FSIZE` et `os.mkfifo` n'existent que sur POSIX ; la CI tourne sur Linux. Un test
propre à POSIX peut porter `pytest.mark.skipif(sys.platform == "win32", ...)` : ce n'est
pas une désactivation, il s'exécute en CI.
