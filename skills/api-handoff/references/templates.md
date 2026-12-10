# Templates

## Header (both types)

```markdown
# <Feature> — <API spec | Integration to-do>

| | |
|---|---|
| Version | 1.3 |
| Last updated | 2026-03-02 |
| Environments | dev, staging (production after sign-off) |
| Checked against | backend release `a1b2c3d` (staging); frontend `origin/main` @ `9f8e7d6` |
```

## A. API spec

````markdown
## Overview

One paragraph: what the flow does, in the order the client calls it.

| Step | Endpoint | New / existing |
|---|---|---|
| 1 | `POST /uploads/presign` | existing, unchanged |
| 2 | `POST /orders` | new |

## Orders API

### `POST /orders`

#### Headers

| Name | Required | Value |
|---|---|---|
| Authorization | yes | `Bearer <token>` |

#### Request body

| Field | Type | Required | Rules |
|---|---|---|---|
| `items` | array of Item | yes | 1–50 items |
| `items[].sku` | string | yes | max 32 chars |
| `note` | string | no | max 500 chars |

```json
{ "items": [{ "sku": "TSHIRT-M", "qty": 2 }], "note": "gift wrap" }
```

#### Response 200

```json
{ "data": { "id": "ord_123", "status": "pending", "total": 1200 } }
```

#### Errors

| HTTP | code | When | What the client shows |
|---|---|---|---|
| 422 | `ITEM_OUT_OF_STOCK` | any item has qty > stock | the item name and remaining stock |
| 422 | `NOTE_TOO_LONG` | note > 500 chars | inline field error |

## Appendix

- Enum `status`: `pending`, `paid`, `cancelled`, `refunded`
- Pagination responses carry `meta.total`, `meta.page`, `meta.per_page`
````

Rules for A:

- List existing endpoints the flow depends on and mark them "unchanged".
- Give an example of every object inside an array; `Item[]` alone is not enough.
- When several errors share one HTTP status, give each code its own row.

## B. Integration to-do list

````markdown
## TL;DR — 3 things to do

| # | What | Priority | Done when | Status |
|---|---|---|---|---|
| 1 | Show the error message for `ITEM_OUT_OF_STOCK` | P0 | the message appears for an out-of-stock cart | open |
| 2 | Read upload limits from `GET /config` instead of constants | P1 | changing the limit on the server changes the UI | partly |
| 3 | Allow the new media host in the image config | P1 | images from the new host render | done |

## 1. Show the error message for `ITEM_OUT_OF_STOCK`

**What to do:** when an order returns `ITEM_OUT_OF_STOCK`, show `message` next to the item.
**Rule:** all business errors carry `code` and a user-facing `message`.
**Example:** (real response JSON)
**Verify:** add more units than are in stock; the message appears.
**Boundaries:** keep the generic error toast for codes you do not handle.

## 2. Read upload limits from `GET /config`

Done: images. Still missing: video limits are hard-coded in `upload.ts`.
...

## Deploy order

1. Backend ships first; old clients keep working because the new field is optional.
2. Frontend ships item 1 and 2 together.
````

Rules for B:

- Each item has the same five parts: what to do, rule, example, verify, boundaries.
- More than one screen for one topic: split it into separate files.
