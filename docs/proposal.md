# Proposal: External JSON Overrides for Product Type Metadata

## ✅ Goal
Allow **per-product-type** metadata to be extended/overridden by an **external JSON document** referenced from `product_types.yml`.

This enables operators to adjust metadata without changing discovery logic.

---

## 📌 Precedence Order
For each product type:

1. **Discovery (client-mode properties)** — base metadata returned by provider parsing.
2. **External JSON override (server mode only)** — applied on top via **deep merge**.

> **Effective = deep_merge(discovered, override_json)**

---

## 🔁 Client vs Server Mode
Mode is determined by the `Gateway(mode=...)` constructor parameter.

- **Client mode** (`mode="client"`):
  - registry = discovery output only
  - `external_metadata` is ignored

- **Server mode** (`mode="server"`):
  - registry starts from discovery output
  - then applies `external_metadata` (if present)

---

## 🧩 Deep Merge Semantics
`deep_merge(base, override)`:

- If both values are **dicts**: merge **recursively**
- Otherwise (lists/scalars): **override replaces base**
- Override always wins on conflicts

Example:

```json
// discovered
{"meta": {"platform": "Sentinel-2", "processingLevel": "L2A"}}

// override
{"meta": {"processingLevel": "L2B", "new": true}}

// result
{"meta": {"platform": "Sentinel-2", "processingLevel": "L2B", "new": true}}
```

---

## ⚠️ Error Handling
If the external JSON is:

- missing
- unreachable (HTTP)
- invalid JSON
- valid JSON but root is not an object/dict

Then:

- do **not** crash
- keep discovered metadata unchanged
- record a **warning** via logger

---

## 🗂️ Path Resolution
If `external_metadata` is a **relative path**, resolve it relative to the directory containing `product_types.yml`.

URLs must be `http://` or `https://`.
