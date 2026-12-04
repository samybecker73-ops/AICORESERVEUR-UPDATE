#!/usr/bin/env python3
"""Sign AICORE Server release metadata with an Ed25519 PKCS#8 private key."""
from __future__ import annotations

import argparse
import base64
import json
import os
from pathlib import Path

from cryptography.hazmat.primitives import serialization
from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PrivateKey

KEY_ID = "aicore-release-ed25519-2026-12"


def canonical_json(value: dict) -> bytes:
    return json.dumps(value, sort_keys=True, separators=(",", ":"), ensure_ascii=False, allow_nan=False).encode("utf-8")


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--payload", required=True, help="JSON file containing the signed payload object")
    parser.add_argument("--output", required=True)
    args = parser.parse_args()

    pem = os.environ.get("AICORE_UPDATE_SIGNING_KEY")
    if not pem:
        raise SystemExit("AICORE_UPDATE_SIGNING_KEY secret is not configured")
    private_key = serialization.load_pem_private_key(pem.encode("utf-8"), password=None)
    if not isinstance(private_key, Ed25519PrivateKey):
        raise SystemExit("AICORE_UPDATE_SIGNING_KEY must be an Ed25519 PKCS#8 private key")

    payload = json.loads(Path(args.payload).read_text(encoding="utf-8"))
    if not isinstance(payload, dict) or payload.get("product") != "AICORE SERVER":
        raise SystemExit("Payload is not an AICORE Server manifest")
    signature = private_key.sign(canonical_json(payload))
    envelope = {
        "signed": payload,
        "signatures": [{
            "keyid": KEY_ID,
            "method": "ed25519",
            "sig": base64.b64encode(signature).decode("ascii"),
        }],
    }
    Path(args.output).write_text(json.dumps(envelope, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
