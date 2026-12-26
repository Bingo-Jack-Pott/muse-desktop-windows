#!/usr/bin/env python3
"""Materialize app.ico (Marley avatar, 16-256 multi-size) from app.ico.b64.

The GitHub connector snapshot push is UTF-8 text only, so the icon travels
as base64 text. Run before dotnet build / NSIS packaging:
    python tools/materialize_icon.py
Verifies SHA256 before writing; refuses to write on mismatch.
"""
import base64
import hashlib
import pathlib
import sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
EXPECTED_SHA256 = "4b7d347ce34bf4e9670fd5ec46d5dbc9e5053515d69815d3e4e15fc2ecb3d715"


def main() -> int:
    data = base64.b64decode((ROOT / "app.ico.b64").read_text())
    digest = hashlib.sha256(data).hexdigest()
    if digest != EXPECTED_SHA256:
        print(f"app.ico.b64 hash mismatch: {digest} != {EXPECTED_SHA256}", file=sys.stderr)
        return 1
    (ROOT / "app.ico").write_bytes(data)
    print(f"app.ico written: {len(data)} bytes sha256 {digest}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
