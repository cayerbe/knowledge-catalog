---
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
