#!/usr/bin/env python3
"""Validate the public AICORE Server signed update manifest in CI."""
from __future__ import annotations

import base64
import json
import re
from datetime import datetime, timezone
from pathlib import Path
from urllib.parse import urlparse

from cryptography.exceptions import InvalidSignature
from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PublicKey

PUBLIC_KEY = base64.b64decode("TJIexOaKeGzVU0M87pg562YLqNb7ZilMQnLnN4s0qeA=", validate=True)
KEY_ID = "aicore-release-ed25519-2026-12"
ASSET_PREFIX = "https://github.com/samybecker73-ops/AICORESERVEUR-UPDATE/releases/download/"
MAX_ASSET_BYTES = 500 * 1024 * 1024


def canonical_json(value: dict) -> bytes:
    return json.dumps(value, sort_keys=True, separators=(",", ":"), ensure_ascii=False, allow_nan=False).encode("utf-8")


def version_parts(value: str) -> tuple[int, int, int]:
    if not isinstance(value, str) or not re.fullmatch(r"\d+\.\d+\.\d+", value):
        raise ValueError("Invalid semantic version")
    return tuple(int(part) for part in value.split("."))


def parse_time(value: str) -> datetime:
    if not isinstance(value, str):
        raise ValueError("Timestamp must be a string")
    parsed = datetime.fromisoformat(value.replace("Z", "+00:00"))
    if parsed.tzinfo is None:
        raise ValueError("Timestamp must include a timezone")
    return parsed.astimezone(timezone.utc)


def main() -> None:
    document = json.loads(Path("latest.json").read_text(encoding="utf-8"))
    assert isinstance(document, dict)
    payload = document["signed"]
    assert payload["schema_version"] == 2
    assert payload["product"] == "AICORE SERVER"
    assert payload["channel"] in {"stable", "beta"}
    latest = version_parts(payload["latest_version"])
    minimum = version_parts(payload["minimum_supported_version"])
    assert latest >= minimum
    published = parse_time(payload["published_at"])
    expires = parse_time(payload["expires_at"])
    now = datetime.now(timezone.utc)
    assert expires > now, "Manifest is expired"
    assert expires > published, "Manifest expiry must be after publication"
    release_url = payload["release_url"]
    parsed_release = urlparse(release_url)
    assert parsed_release.scheme == "https" and parsed_release.hostname == "github.com"
    assert parsed_release.path.startswith("/samybecker73-ops/AICORESERVEUR-UPDATE/releases")

    signatures = document["signatures"]
    assert isinstance(signatures, list) and signatures
    signature = next(s for s in signatures if s.get("keyid") == KEY_ID and s.get("method") == "ed25519")
    Ed25519PublicKey.from_public_bytes(PUBLIC_KEY).verify(
        base64.b64decode(signature["sig"], validate=True), canonical_json(payload)
    )

    assets = payload.get("assets", [])
    assert isinstance(assets, list) and len(assets) <= 10
    seen: set[str] = set()
    for asset in assets:
        assert re.fullmatch(r"aicore-server-v\d+\.\d+\.\d+\.tar\.gz", asset["name"])
        assert asset["platform"] == "linux-docker-compose"
        assert asset["url"].startswith(ASSET_PREFIX)
        parsed = urlparse(asset["url"])
        assert parsed.scheme == "https" and parsed.hostname == "github.com"
        assert re.fullmatch(r"[a-fA-F0-9]{64}", asset["sha256"])
        assert isinstance(asset["size_bytes"], int) and not isinstance(asset["size_bytes"], bool)
        assert 1 <= asset["size_bytes"] <= MAX_ASSET_BYTES
        assert asset["name"] not in seen, "Duplicate release asset"
        seen.add(asset["name"])

    print(f"Verified signed AICORE Server manifest {payload['latest_version']} ({len(assets)} assets)")


if __name__ == "__main__":
    main()
