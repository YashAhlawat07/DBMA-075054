# Assignment 1 — Viva Preparation

Be ready to explain *why*, not recite. Short model answers; follow-ups in italics.

## Domain and data
**Why an online store?** Several related entities, mixed types, clear business rules (totals, shipping, payment/status), easy to explain. *Why not healthcare?* Sensitive-data optics even if synthetic.
**Is the data real?** No — synthetic, seeded (`20250101`) generator. Findings describe the generator's rules, not the real world. *Why is that acceptable?* The assignment asks for a created dataset; I labelled it and documented every rule.
**What does one document represent?** customer / product / order (with lines) / review.
**Why ~600 orders?** Enough that each filter/group returns non-trivial results; small enough to reason about by hand.

## Model: embed vs reference
**Rule:** embed what is owned by, bounded by and read with the parent; reference what is unbounded, shared or queried independently.
- Order lines → embedded: no life without the order, read together, atomic write.
- Addresses → embedded: ≤ 2 per customer.
- Specs → embedded object: one-to-one, differs by category (flexible schema).
- Orders → customer: **referenced**, because a customer's orders are unbounded and queried on their own.
- Orders ↔ products: **many-to-many** via `items[].product_id`; products change independently (price, stock).
- Reviews → referenced: unbounded, written later, queried by product.
*Why not copy the product name into each line?* Faster reads but can go stale; I chose consistency and pay with a `$lookup`. *What would change your mind?* If product names were immutable and the name were shown on every order read — then denormalise (the "extended reference" pattern).
*Why did the 7 CSV tables become 4 collections?* Embedding removed three link/child tables; I did not copy the relational design.

## Fields worth knowing
`_id` = business key (string) so documents are self-describing. `*_inr` doubles (INR, 2 d.p.; for real money use Decimal128 — a limitation). `delivered_date` omitted (not null) when not applicable; `{$exists:false}` finds those. `pincode` is a string to keep leading zeros. `discount_pct` is a whole-number percent.

## Cleaning and validation
**What did you find?** 57 checks, 0 issues before and after. I report that and did not invent errors. *How do you know the checks work?* `03_test_validators.py` injects defects into an in-memory copy and shows each is caught. *What did cleaning actually do?* Type casting (everything in a CSV is text), restructuring into documents, whitespace/spelling normalisation (0 changes). *Outliers?* 36 order totals above the Tukey fence; inspected — multi-unit baskets, rule-consistent, retained. *Why not delete outliers?* Large is not wrong; the official checklist says investigate.
Business rules: line total = qty × price × (1 − disc); subtotal = Σ lines; total = subtotal + shipping; shipping free from ₹999 else ₹49; payment status consistent with order status; reviews only for Delivered orders by the buyer.

## Queries — how to explain
- `countDocuments(filter)` counts matches; `estimatedDocumentCount()` uses metadata only.
- Projection `{_id:0, name:1}` — inclusion list; sort `{price:-1, name:1}` compound; `limit` after `sort`.
- `$in` list match, `$or` alternatives; implicit AND for several keys.
- Dot notation `payment.method`, `items.product_id` (array: any element matches).
- `$elemMatch` — conditions must hold **on the same element**. F10 shows 44 vs 67: without it you over-count.
- `$lookup` — left outer join: `localField` → `foreignField`; produces an array → `$unwind`.
- L2 stage order: `$match` (cut data early, uses index) → `$unwind items` → `$lookup products` → `$group` → `$set` round → `$sort`. *Why `$match` first?* Fewer documents flow into the expensive stages.
- L4 volume floor: ratings averaged over < 5 reviews are unreliable; the official page warns against ranking rates without a floor.
- Revenue = net line totals (after discount, excl. shipping), Delivered only. Reconciled: category revenue + delivered shipping = delivered order totals.
- Validation: `$jsonSchema` rejects bad inserts (error 121); unique index rejects duplicates (11000).

## Likely questions
1. Why strings for `_id`? 2. What is a multikey index? (index over array elements; `items.product_id`.) 3. What happens if an order document grows large? (16 MB limit — bounded lines make it safe.) 4. How would you model price changes? (price history sub-array or `price_at_order` — already `unit_price_inr` on the line.) 5. Transactions? (single-document writes are atomic, which is why lines are embedded.) 6. Why synthetic data results should not be generalised. 7. Show me how you verified output. (`04_verify_outputs.py` recomputes from raw CSV: 18/18.) 8. What is the limitation of `$lookup`? (not a true join optimiser; index the foreign field.)

## Follow-ups to rehearse
What if two customers share an email? What if a product is deleted — what happens to historic orders (lines keep `product_id`; broken-reference check R3)? How would you shard orders? (by `customer_id` or date). Difference between `find().count()` and `countDocuments`?
