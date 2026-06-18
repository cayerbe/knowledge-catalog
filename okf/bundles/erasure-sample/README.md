# OKF erasure profile — worked sample

A minimal, self-contained demonstration of the opt-in erasure conformance
profile proposed for OKF v0.1: a concept is erased **in place** by replacing it
with a `Tombstone`, so inbound cross-links resolve to a declared absence instead
of dangling and disclosing the erased concept's path.

## What's here

```
okf-erasure-sample/
├── bundle/                       # the conformant OKF bundle (POST-erasure)
│   ├── index.md
│   ├── log.md                    # append-only; erasure entry carries no PII
│   ├── tables/
│   │   ├── index.md
│   │   ├── orders.md             # inbound link to customers now resolves to a Tombstone
│   │   └── customers.md          # ← the Tombstone (same path / concept ID as the erased concept)
│   ├── metrics/
│   │   ├── index.md
│   │   └── weekly_active_users.md
│   └── certs/
│       └── customers-erasure-2026-06-18.json   # strawman cert (format out of scope)
└── verification/                 # NOT part of the bundle — reviewer reproducibility only
    ├── pre-erasure/tables/customers.md          # the original (synthetic PII)
    ├── key.txt                                  # the producer HMAC key (sample only)
    └── verify.py                                # recompute the commitment, check the Tombstone
```

The `verification/` tree exists only so a reviewer can recompute the commitment.
In production it never ships: the producer holds the original and the key; the
bundle that travels contains only the Tombstone, the log entry, and the cert
pointer.

## The before → after

Before: `tables/customers.md` is a normal concept carrying a synthetic personal
record. `orders.md` and `weekly_active_users.md` link to it.

After: `tables/customers.md` is a `Tombstone` at the **same path**. Its body
holds no recoverable content; its frontmatter records when/why, a pointer to an
erasure certificate, and a salted/keyed commitment over the pre-erasure bytes.
The inbound links still resolve — to an intentional Tombstone, not a dangling
target that would itself name the erased concept.

## Verify it (deterministic, byte-reproducible)

```
cd okf-erasure-sample
python3 verification/verify.py
```

This recomputes `base64(HMAC-SHA256(key, pre-erasure bytes))` and checks it
against the `commitment` in the Tombstone frontmatter. Same inputs → same
commitment, byte for byte. A holder of the original can confirm the Tombstone
corresponds to it; the Tombstone alone discloses nothing recoverable.

## Honest limits (the same three the proposal front-loads)

- **OKF can't make git forget.** This governs the working tree and provides a
  portable attestation. History rewriting and erasing the underlying datastore
  remain the producer's responsibility.
- **The path is identity, so the path still leaks.** Tombstoning in place removes
  the dangling-link disclosure, but the string `tables/customers` still names the
  former concept. Closing that needs opaque paths, which this profile does not do.
- **`log.md` travels with the bundle.** The erasure entry is written with no PII
  and no recoverable rendering — otherwise the leak just moves into the history.

## Certificate format

Intentionally out of scope. OKF would define only the pointer convention and the
no-PII / commitment rules. The `.json` here is an illustrative strawman so the
pointer resolves; the real cert spec belongs in an open companion.
