---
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
