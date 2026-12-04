# AICORESERVEUR-UPDATE changelog

## 0.3.0 — 2026-12-04 — publication préparée

- Workflow GitHub Actions de publication depuis le dépôt privé AICORESERVEUR.
- Réassemblage et contrôle SHA-256 du bundle source segmenté.
- Tests backend et build/type-check frontend avant publication.
- Création ou mise à jour idempotente d'une GitHub Release.
- Signature Ed25519 du manifeste et vérification renforcée en CI.
- Intégration du client de mise à jour et de l'agent hôte avec vérification d'intégrité et rollback.
- La première release installable doit encore être déclenchée après configuration des secrets GitHub Actions requis.

## 0.2.0 — 2026-12-04

- Première version du manifeste public AICORE Server.
- Contrat JSON du flux de mises à jour documenté.
- Le canal initial annonce les métadonnées mais aucun paquet installable.
