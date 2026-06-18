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

## Validated against this repo's reference tooling

This bundle was run through the repo's own `enrichment_agent` modules:

- `OKFDocument.validate()` — passes on **every** doc, including the Tombstone.
- `viewer.generate_visualization()` — renders **4 concepts / 4 edges**; the
  Tombstone is a live node and its inbound links resolve.

Two things the tooling forced, both worth knowing:

1. **A Tombstone must still carry the base required fields**
   (`type`, `title`, `description`, `timestamp`) — the reference parser rejects
   any doc missing them, despite the spec text naming only `type`. The catch:
   a real `title`/`description` would *re-disclose* the erased concept. So the
   Tombstone uses deliberately non-disclosing values (`title: Erased concept`,
   a generic `description`). This is a profile rule, not just a sample detail.
2. **Cross-links are relative, not absolute.** Bundle-absolute (`/tables/…`)
   links are spec-legal (§5.1) but the reference viewer renders **zero edges**
   for them — a known bug, already reported as issue #48 (not this sample's
   finding). An all-absolute bundle would make the "inbound links resolve to the
   Tombstone" point invisible, so this sample uses relative links (as every
   bundle in the repo does) to sidestep #48 and keep the Tombstone's inbound
   edges rendering.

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
