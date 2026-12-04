# AICORESERVEUR-UPDATE

Public update feed for AICORE Server.

The AICORE Server administration application reads `latest.json` over HTTPS from:

`https://raw.githubusercontent.com/samybecker73-ops/AICORESERVEUR-UPDATE/main/latest.json`

## Files

- `latest.json`: stable channel manifest, current release metadata and release notes.
- `manifest.schema.json`: JSON Schema describing the manifest format.
- `CHANGELOG.md`: public release history.

## Security model

- This repository contains public update metadata only.
- No GitHub token or deployment secret belongs in this repository or in the AICORE Server frontend.
- AICORE Server checks the manifest from its backend over HTTPS.
- Version detection is not installation. Package download, signature verification, installation and rollback are separate capabilities and are not enabled in the initial AICORE Server build.
- Future packages must include SHA-256 checksums and a cryptographic signature verified by the updater before installation.

## Publishing future releases

1. Build and test a release from the private `AICORESERVEUR` source repository.
2. Publish the release artifacts and a matching GitHub Release here.
3. Update `latest.json` with the exact version, release URL, notes, artifact URLs, checksums and signature metadata.
4. Confirm the manifest passes the repository workflow and that the AICORE Server Update Center reports the expected version.
5. Keep the previous stable release available for recovery.

The initial 0.2.0 manifest establishes the update channel. It does not advertise an installable package; automatic installation remains disabled.
