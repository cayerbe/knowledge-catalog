---
type: Tombstone
erased: 2026-06-18T09:00:00Z
erasure_reason: gdpr-art-17
certificate: /certs/customers-erasure-2026-06-18.json
commitment: slkFsJBdJflYZnrJaVadj9tw0YFTmp/6sAwVGf5EAy4=
commitment_alg: HMAC-SHA256
---
This concept was erased. Its prior content is intentionally unrecoverable from
this bundle. Inbound links (e.g. from [orders](/tables/orders.md)) resolve here,
so the graph stays intact and the absence is declared rather than inferred.

The `commitment` above is a salted/keyed HMAC over the pre-erasure bytes; a
holder of the original can verify correspondence without this Tombstone
disclosing the erased content. See the linked certificate for the authorized
erasure claim about the underlying data.
