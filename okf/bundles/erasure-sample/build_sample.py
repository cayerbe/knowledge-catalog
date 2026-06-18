#!/usr/bin/env python3
"""Generate the OKF erasure-profile worked sample.

Produces a small OKF bundle in two states (pre-erasure and post-erasure),
computes a real salted/keyed commitment (HMAC-SHA256) over the EXACT bytes of
the pre-erasure concept, and writes a Tombstone + certificate + append-only log
entry that reference it. A verifier recomputes the commitment so the whole thing
is deterministic and byte-reproducible.
"""

import base64
import hashlib
import hmac
import os
import pathlib

ROOT = pathlib.Path(__file__).parent / "okf-erasure-sample"
BUNDLE = ROOT / "bundle"
VERIF = ROOT / "verification"

# Sample producer key. In production this is producer-custody and never ships.
KEY = b"sample-producer-key-DO-NOT-USE-IN-PRODUCTION"
COMMITMENT_ALG = "HMAC-SHA256"


def w(path: pathlib.Path, text: str):
    path.parent.mkdir(parents=True, exist_ok=True)
    # Normalise to a single trailing newline so bytes are stable/reproducible.
    path.write_text(text.rstrip("\n") + "\n", encoding="utf-8")


# ---------------------------------------------------------------------------
# 1. The PRE-ERASURE concept (carries synthetic personal data).
#    This is what must become unrecoverable. It is written to verification/
#    ONLY so a reviewer can recompute the commitment; it is NOT part of the
#    conformant bundle and would never ship in production.
# ---------------------------------------------------------------------------
pre_customers = """---
type: BigQuery Table
title: Customers
description: One row per registered customer, including contact details.
resource: https://console.cloud.google.com/bigquery?p=acme&d=retail&t=customers
tags: [retail, pii]
timestamp: 2026-05-28T14:30:00Z
---
# Schema

| Column | Type | Description |
|--------------|--------|-----------------------------------------|
| `customer_id` | STRING | Globally unique customer identifier. |
| `full_name` | STRING | Customer's full name. |
| `email` | STRING | Customer's contact email. |
| `signup_ts` | TIMESTAMP | Account creation time. |

## Example row

A single illustrative record (synthetic):

| customer_id | full_name | email | signup_ts |
|-------------|----------------|----------------------------|----------------------|
| c_00417 | Jordan Rivera | jordan.rivera@example.com | 2025-11-02T09:14:00Z |

Joined to [orders](/tables/orders.md) on `customer_id`; feeds
[weekly active users](/metrics/weekly_active_users.md).
"""

w(VERIF / "pre-erasure" / "tables" / "customers.md", pre_customers)

# ---------------------------------------------------------------------------
# 2. Compute the commitment over the EXACT pre-erasure bytes.
# ---------------------------------------------------------------------------
pre_bytes = (VERIF / "pre-erasure" / "tables" / "customers.md").read_bytes()
digest = hmac.new(KEY, pre_bytes, hashlib.sha256).digest()
commitment = base64.b64encode(digest).decode("ascii")
sha256_plain = hashlib.sha256(pre_bytes).hexdigest()  # shown only for contrast
print(f"pre-erasure bytes : {len(pre_bytes)}")
print(f"commitment (HMAC) : {commitment}")

# ---------------------------------------------------------------------------
# 3. The POST-ERASURE bundle. customers.md is replaced IN PLACE by a Tombstone.
# ---------------------------------------------------------------------------
w(BUNDLE / "index.md", """---
okf_version: "0.1"
type: Bundle
title: ACME Retail (erasure sample)
description: Minimal OKF bundle demonstrating an opt-in erasure conformance profile.
timestamp: 2026-06-18T09:00:00Z
---
A worked example of a concept being erased in place via a Tombstone.

- [tables](/tables/index.md)
- [metrics](/metrics/index.md)
- [change log](/log.md)
""")

w(BUNDLE / "tables" / "index.md", """---
type: Index
title: Tables
description: Table concepts in the retail bundle.
timestamp: 2026-06-18T09:00:00Z
---
- [orders](/tables/orders.md)
- [customers](/tables/customers.md) — erased (Tombstone)
""")

w(BUNDLE / "tables" / "orders.md", """---
type: BigQuery Table
title: Orders
description: One row per completed customer order.
resource: https://console.cloud.google.com/bigquery?p=acme&d=retail&t=orders
tags: [retail]
timestamp: 2026-05-28T14:30:00Z
---
# Schema

| Column | Type | Description |
|--------------|--------|---------------------------------|
| `order_id` | STRING | Globally unique order id. |
| `customer_id` | STRING | References the customer. |
| `total` | NUMERIC | Order total in EUR. |

The `customer_id` foreign key points at [customers](/tables/customers.md).
This inbound link now resolves to a Tombstone rather than dangling.
""")

# The Tombstone — same path / concept ID as the erased concept.
w(BUNDLE / "tables" / "customers.md", f"""---
type: Tombstone
erased: 2026-06-18T09:00:00Z
erasure_reason: gdpr-art-17
certificate: /certs/customers-erasure-2026-06-18.json
commitment: {commitment}
commitment_alg: {COMMITMENT_ALG}
---
This concept was erased. Its prior content is intentionally unrecoverable from
this bundle. Inbound links (e.g. from [orders](/tables/orders.md)) resolve here,
so the graph stays intact and the absence is declared rather than inferred.

The `commitment` above is a salted/keyed HMAC over the pre-erasure bytes; a
holder of the original can verify correspondence without this Tombstone
disclosing the erased content. See the linked certificate for the authorized
erasure claim about the underlying data.
""")

w(BUNDLE / "metrics" / "index.md", """---
type: Index
title: Metrics
description: Metric concepts in the retail bundle.
timestamp: 2026-06-18T09:00:00Z
---
- [weekly active users](/metrics/weekly_active_users.md)
""")

w(BUNDLE / "metrics" / "weekly_active_users.md", """---
type: Metric
title: Weekly Active Users
description: Distinct customers with at least one order in a trailing 7-day window.
timestamp: 2026-05-28T14:30:00Z
---
Computed over [orders](/tables/orders.md), keyed by the customer identifier
formerly described in [customers](/tables/customers.md) (now a Tombstone).
""")

# Append-only history. The erasure entry itself carries NO personal data.
w(BUNDLE / "log.md", """---
type: Log
title: Change log
description: Append-only history of bundle updates.
timestamp: 2026-06-18T09:00:00Z
---
- 2026-05-28T14:30:00Z — initial bundle: orders, customers, weekly_active_users.
- 2026-06-18T09:00:00Z — erased concept `tables/customers` (reason: gdpr-art-17);
  replaced in place with a Tombstone; certificate
  `/certs/customers-erasure-2026-06-18.json`; commitment alg HMAC-SHA256.
""")

# ---------------------------------------------------------------------------
# 4. The certificate. Format is intentionally OUT OF SCOPE for OKF; this is an
#    illustrative strawman so the Tombstone's pointer resolves to something.
# ---------------------------------------------------------------------------
cert = f"""{{
  "_note": "Illustrative only. OKF defines the POINTER + no-PII/commitment rules, NOT this format. The cert spec belongs in an open companion.",
  "cert_id": "customers-erasure-2026-06-18",
  "subject_concept_id": "tables/customers",
  "erased": "2026-06-18T09:00:00Z",
  "erasure_reason": "gdpr-art-17",
  "commitment": "{commitment}",
  "commitment_alg": "{COMMITMENT_ALG}",
  "authorized_by": "data-protection@acme.example",
  "issuer": "acme-retail-producer",
  "signature": "<producer signature over the fields above — placeholder>"
}}
"""
w(BUNDLE / "certs" / "customers-erasure-2026-06-18.json", cert)

# ---------------------------------------------------------------------------
# 5. The verifier + sample key (verification/ is NOT part of the bundle).
# ---------------------------------------------------------------------------
w(VERIF / "key.txt", KEY.decode("ascii"))

w(VERIF / "verify.py", '''#!/usr/bin/env python3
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
m = re.search(r"^commitment:\\s*(.+)$", tomb, re.M)
recorded = m.group(1).strip() if m else None

print("recomputed:", recomputed)
print("recorded  :", recorded)
if recorded == recomputed:
    print("MATCH — Tombstone commitment corresponds to the pre-erasure bytes.")
    sys.exit(0)
print("MISMATCH")
sys.exit(1)
''')

print("done")
