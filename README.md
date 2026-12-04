# AICORESERVEUR-UPDATE

Dépôt public du canal de mises à jour AICORE Server. Il expose uniquement des métadonnées signées et des paquets de publication ; le code source complet demeure dans le dépôt privé `AICORESERVEUR`.

## Manifeste public

Le serveur AICORE consulte, côté backend, le manifeste :

`https://raw.githubusercontent.com/samybecker73-ops/AICORESERVEUR-UPDATE/main/latest.json`

Le document est un enveloppe signée Ed25519. La clé publique correspondante est épinglée dans le code AICORE Server. Chaque paquet déclaré contient un nom de plateforme, une URL GitHub Release, une taille et un SHA-256. Le client et l'agent hôte vérifient indépendamment la signature et l'intégrité.

## Publication d'une version

Le workflow manuel **Actions → Publish AICORE Server update → Run workflow** :

1. récupère l'archive source segmentée du dépôt privé ;
2. vérifie la continuité des segments et le SHA-256 de l'archive source ;
3. vérifie la version et les marqueurs du produit ;
4. exécute les tests backend et le contrôle de type/build frontend ;
5. fabrique le paquet Linux Docker Compose et calcule son SHA-256 ;
6. crée ou met à jour la GitHub Release versionnée ;
7. signe le manifeste Ed25519 et publie `latest.json`.

Un tag déjà publié peut être réutilisé pour terminer une publication interrompue ; le paquet de release est remplacé avec `--clobber`. Pour une vraie nouvelle version, utiliser un nouveau numéro sémantique.

## Secrets GitHub Actions requis

Dans Settings → Secrets and variables → Actions de ce dépôt, créer :

- `AICORE_SOURCE_TOKEN` : Fine-grained Personal Access Token limité au dépôt privé `samybecker73-ops/AICORESERVEUR`, permission **Contents: Read-only**.
- `AICORE_UPDATE_SIGNING_KEY` : contenu PEM complet de la clé privée Ed25519 de signature. Cette clé ne doit jamais être committée, intégrée au frontend ou distribuée dans l'application.

Le workflow possède `contents: write` pour publier les GitHub Releases et mettre à jour le manifeste. Le token source est utilisé uniquement pour lire le dépôt privé.

## Sécurité du déploiement

Le client web vérifie seulement les informations de mise à jour. L'installation privilégiée est confiée à l'agent hôte `aicore-updater` sur le serveur Debian. Il vérifie à nouveau la signature, télécharge depuis le dépôt autorisé, contrôle le SHA-256, rejette les chemins et types de fichiers dangereux, déploie une version dans un dossier dédié puis effectue un contrôle de santé. En cas d'échec, il tente de restaurer la version précédente.

L'agent ne réalise pas de migrations de base de données arbitraires. Les changements de schéma devront rester rétrocompatibles et disposer d'une sauvegarde dédiée. Il s'agit d'un mécanisme ciblé AICORE, pas d'une implémentation complète de TUF.
