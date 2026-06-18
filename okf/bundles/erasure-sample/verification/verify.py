#!/usr/bin/env python3
"""Reproduce and check the Tombstone commitment.

Recomputes base64(HMAC-SHA256(key, pre-erasure bytes)) and compares it to the
`commitment` recorded in the Tombstone frontmatter. Deterministic: same inputs
-> same commitment, byte for byte. Exits non-zero on mismatch.

Run from the sample root:  python verification/verify.py
"""
import base64, hashlib, hmac, pathlib, re, sys

root = pathlib.Path(__file__).resolve().parent.parent
key = (root / "verification" / "key.txt").read_text().strip().encode()
pre = (root / "verification" / "pre-erasure" / "tables" / "customers.md").read_bytes()
tomb = (root / "bundle" / "tables" / "customers.md").read_text()

recomputed = base64.b64encode(hmac.new(key, pre, hashlib.sha256).digest()).decode()
m = re.search(r"^commitment:\s*(.+)$", tomb, re.M)
recorded = m.group(1).strip() if m else None

print("recomputed:", recomputed)
print("recorded  :", recorded)
if recorded == recomputed:
    print("MATCH — Tombstone commitment corresponds to the pre-erasure bytes.")
    sys.exit(0)
print("MISMATCH")
sys.exit(1)
