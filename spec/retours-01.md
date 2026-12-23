# Retours sur la livraison 1 (v0.1.0)

Constatés sur le commit `9274fc8`, à traiter par de nouvelles sessions.

- Origine « porteur » : demande du porteur, qui complète la spécification et prime sur elle en cas d'écart.
- Origine « vérification finale » : constat d'un agent, transmis avec l'accord du porteur. Il signale un écart à la spécification et ne la modifie pas.

## Retour 1 — Export vers le fichier de stockage lui-même : perte silencieuse de toutes les notes

- Nature : Défaut
- Origine : vérification finale
- Attendu : Idéalement un refus (code 1/2 avec message) ou un avertissement quand CHEMIN est le fichier de stockage ; au minimum le carnet reste lisible.

Étapes : CARNET_FICHIER=$R/notes.json ; carnet ajouter "note précieuse 1" ; carnet ajouter "note précieuse 2" ; carnet exporter $R/notes.json ; carnet lister
Obtenu : Code 0, le fichier notes.json est remplacé par le Markdown de l'export ; `carnet lister` renvoie ensuite code 1 « n'est pas un JSON valide » ; les notes ne sont plus lisibles par l'outil. Conforme au critère « un fichier existant à CHEMIN est écrasé », mais aucune protection du carnet lui-même.
Gravité : majeur

## Retour 2 — Ajouts simultanés : perte silencieuse de notes (pas de verrou)

- Nature : Défaut
- Origine : vérification finale
- Attendu : 30 notes conservées, ou une erreur signalée si l'écriture concurrente n'est pas supportée.

Étapes : CARNET_FICHIER=$R/notes.json ; for i in $(seq 1 30); do carnet ajouter "note $i" & done; wait ; carnet lister | wc -l (répété 4 fois)
Obtenu : 23, 28, 25 et 26 notes sur 30 ; chaque commande a renvoyé code 0 sans avertissement ; le fichier reste un JSON valide (écriture atomique) mais des notes disparaissent (lecture-modification-écriture sans verrou).
Gravité : majeur

## Retour 3 — Écriture de l'export non atomique : destination tronquée si l'écriture est interrompue

- Nature : Défaut
- Origine : vérification finale
- Attendu : Soit l'ancien contenu de la destination, soit l'export complet (écriture par fichier temporaire + renommage, comme le stockage).

Étapes : Carnet de 2000 notes (~1,3 Mo d'export) ; `printf 'CONTENU IMPORTANT…' > export.md` ; `( ulimit -f 4 ; carnet exporter export.md )` tue le processus en pleine écriture
Obtenu : Code 1 avec message français, mais export.md est laissé tronqué à 4096 octets sur 1365801 : l'ancien contenu est détruit et le fichier partiel reste. Le fichier est régénérable par un nouvel export, d'où gravité mineure.
Gravité : mineur

## Retour 4 — Pouvoir supprimer une note par son numéro

- Nature : Amélioration
- Origine : porteur
- Attendu : carnet lister affiche un numéro devant chaque note. carnet supprimer NUMÉRO retire cette note. Un numéro inexistant affiche un message clair en français et ne change rien
