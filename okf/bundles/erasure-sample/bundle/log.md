---
type: Log
title: Change log
description: Append-only history of bundle updates.
timestamp: 2026-06-18T09:00:00Z
---
- 2026-05-28T14:30:00Z — initial bundle: orders, customers, weekly_active_users.
- 2026-06-18T09:00:00Z — erased concept `tables/customers` (reason: gdpr-art-17);
  replaced in place with a Tombstone; certificate
  `/certs/customers-erasure-2026-06-18.json`; commitment alg HMAC-SHA256.
