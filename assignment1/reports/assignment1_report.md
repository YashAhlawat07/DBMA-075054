# Assignment 1 — MongoDB Basics & Data Preparation

**Course:** Big Data Management & Analytics (BDMA), FORE School of Management, PGDM — Big Data Analytics  
**Student:** Yash Ahlawat (roll number: **[to be added]**)  
**Repository:** https://github.com/YashAhlawat07/DBMS-Individual-Assignment-1 (folder `assignment1/`)  
**Deadline:** TBC on the LMS (not assumed)

**Data notice:** every record in this assignment is **SYNTHETIC**, produced by a seeded Python script. No real customers, orders or brands are represented. Names and e-mails use the reserved `example.com` domain.

**AI-use disclosure:** an AI assistant (Antigravity / Claude) was used to research the requirements, draft the generator, cleaning, validation and query scripts, debug them and draft this report. Every script was executed and every number below is read from the actual outputs; I am responsible for understanding and explaining all of it.


## 1. Domain selection

| Candidate | Entities | Embedding vs referencing | Assessment |
|---|---|---|---|
| Online store (chosen) | customers, products, orders, order lines, reviews | Rich: lines embedded, customers/products referenced, M:N via lines | Natural fit for documents; familiar business; clear validation rules (totals, shipping, payment, dates) |
| Library management | members, books, loans | Few entities; loans are simple | Less variety of numeric data/business rules |
| Logistics / deliveries | shipments, hubs, drivers | Time-series heavy | Needs geospatial/time modelling beyond basics |
| Healthcare appointments | patients, doctors, visits | Sensitive in nature even if synthetic | Avoided for privacy optics |
| Restaurant orders | menu, orders, tables | Similar to retail but smaller | Retail chosen for richer relationships |

**Choice:** a direct-to-consumer (D2C) Indian online store, FY 2025. It has several related entities, meaningful identifiers (`C0001`, `P0001`, `O000005`), mixed types (strings, enums, numbers, dates, booleans, arrays, sub-documents), strict business rules, and is easy to explain in a viva.


## 2. What one document represents and how data was created

- `customers`: one registered customer (with their saved addresses embedded).
- `products`: one catalogue item (with a flexible `specs` sub-document).
- `orders`: one customer order (with payment, shipping snapshot and order lines embedded).
- `reviews`: one customer review of one product in one delivered order.

**Generation method.** `scripts/01_generate_raw_data.py` (random seed 20250101) writes seven flat CSV files to `data/raw/`, mimicking a relational operational export in which every value is text: 200 customers (+252 addresses), 60 products, 600 orders with 1143 order lines, and 279 reviews. Rules: signup dates 2023-01-01 to 2025-09-30; orders in calendar 2025 and never before the customer's signup; 1–5 lines per order, each product at most once per order; unit price equals the catalogue price (no price history); discount in {0,5,10,15,20}%; shipping Rs 49 unless subtotal >= Rs 999; statuses Delivered/Shipped/Cancelled/Returned/Placed with compatible payment status; delivered 2–8 days after order; reviews only for Delivered orders, by the buyer, for a product in the order, 1–14 days after delivery; prices drawn from plausible per-product bands (e.g. earbuds Rs 799–4,999).

**Why this size.** About 600 orders, 1,100 lines and 280 reviews are enough for every filter, join and grouping in the assignment to return non-trivial results (e.g. 5 statuses, 6 categories, 12 cities), yet small enough to inspect by hand and explain in a viva. **Assumptions/limitations:** no GST breakdown, no price history, one currency, one year, templated review text, product popularity and customer behaviour follow simple random rules and are not real observations.


## 3. Database model

Database `d2c_store_a1`; collections `customers`, `products`, `orders`, `reviews`. Primary keys are string business identifiers stored as `_id`.

![Figure 1 — Document model and references](../diagrams/relationship_diagram.png)
*Figure 1 — Document model and references*

| Relationship | Type | Implementation | Why |
|---|---|---|---|
| customer → addresses | One-to-many (small, bounded) | Embedded array `customers.addresses` | Always read with the customer; at most 2 per customer; no independent life |
| product → specs | One-to-one | Embedded object `products.specs` | Read with the product; keys differ by category (flexible schema) |
| order → order lines | One-to-many | Embedded array `orders.items` | Lines never exist without the order; the order is read/written as one unit (atomic write) |
| order → shipping / payment | One-to-one | Embedded objects | Snapshot at order time; address may later change on the customer |
| customer → orders | One-to-many (unbounded) | Reference `orders.customer_id` | Orders grow without limit; avoids 16 MB document growth; orders queried independently |
| orders ↔ products | Many-to-many | Reference `items[].product_id` in the embedded lines (link table folded into the order) | A product appears in many orders and an order has many products; products change independently |
| reviews → product / customer / order | Many-to-one x3 | References on the review document | Reviews are unbounded, queried by product, and written later than the order |

**Embed vs reference rule used:** embed data that is *owned by, bounded by and read together with* its parent; reference data that is *unbounded, shared or queried independently*. This is deliberately **not** the relational layout: five of the seven raw CSV tables (addresses, specs, order lines, plus shipping/payment columns) disappear into their parents, so the common query "show an order with its lines" needs no join.

The trade-off: revenue-by-category needs a `$unwind` and a `$lookup` (query L2), and product names are not copied into lines. Duplicating the product name into each line would be faster to read but could become stale; the current choice favours consistency. Sample documents are in `documentation/sample_documents.md`; the full field list is in `documentation/data_dictionary.md`.

```
// sample customers document
{
 "_id": "C0001",
 "full_name": "Rahul Bose",
 "email": "rahul.bose1@example.com",
 "tier": "Regular",
 "signup_date": {
  "$date": "2025-06-19T00:00:00Z"
 },
 "addresses": [
  {
   "label": "Home",
   "line1": "210 Market Road",
   "city": "Kolkata",
   "state": "West Bengal",
   "pincode": "700655",
   "is_default": true
  }
 ]
}
```

```
// sample orders document
{
 "_id": "O000001",
 "customer_id": "C0021",
 "order_date": {
  "$date": "2025-02-03T00:00:00Z"
 },
 "status": "Delivered",
 "payment": {
  "method": "Credit Card",
  "status": "Paid"
 },
 "shipping": {
  "city": "Mumbai",
  "state": "Maharashtra",
  "pincode": "400643",
  "fee_inr": 0.0
 },
 "items": [
  {
   "line_no": 1,
   "product_id": "P0050",
   "quantity": 1,
   "unit_price_inr": 1699.0,
   "discount_pct": 0,
   "line_total_inr": 1699.0
  },
  {
   "line_no": 2,
   "product_id": "P0031",
   "quantity": 1,
   "unit_price_inr": 3949.0,
   "discount_pct": 0,
   "line_total_inr": 3949.0
  },
  {
   "line_no": 3,
   "product_id": "P0020",
   "quantity": 1,
   "unit_price_inr": 1199.0,
   "discount_pct": 0,
   "line_total_inr": 1199.0
  }
 ],
 "subtotal_inr": 6847.0,
 "total_amount_inr": 6847.0,
 "delivered_date": {
  "$date": "2025-02-08T00:00:00Z"
 }
}
```


## 4. Data dictionary (summary)

The complete dictionary — field, description, type, unit, allowed values, whether missing is valid, example and validation rule for every field — is in `documentation/data_dictionary.md` (46 field entries). Key conventions: INR for all money (`*_inr`), percentages as whole numbers (`discount_pct`), dates as BSON Date at UTC midnight, enums enforced by `$jsonSchema`. The only optional field is `orders.delivered_date` (omitted for orders not yet/never delivered) and the free-text `review_text`.

| Collection | Field | Type | Allowed values | Missing valid? |
|---|---|---|---|---|
| customers | _id | string | C + 4 digits | No |
| customers | tier | string (enum) | Regular, Silver, Gold | No |
| products | _id | string | P + 4 digits | No |
| products | price_inr | double | > 0, <= 2 decimals | No |
| orders | _id | string | O + 6 digits | No |
| orders | status | string (enum) | Placed, Shipped, Delivered, Cancelled, Returned | No |
| orders | payment.method | string (enum) | UPI, Credit Card, Debit Card, Net Banking, COD | No |
| orders | items[].quantity | int | 1 .. 10 | No |
| orders | items[].discount_pct | int | 0 .. 50 (observed 0,5,10,15,20) | No |
| orders | delivered_date | date | 0..30 days after order_date | Yes - field is omitted unless  |
| reviews | _id | string | R + 5 digits | No |
| reviews | rating | int | 1 .. 5 | No |


## 5. Data cleaning and validation

57 checks covering the twelve required categories were run on the **raw** CSVs and re-run on the **cleaned** documents (`scripts/02_clean_validate.py`; full table in `documentation/cleaning_log.md`; machine log `outputs/cleaning_log.json`). **Result: 0 issues were found before cleaning and 0 after.** The raw export was generated under explicit rules, so it contained no duplicates, bad dates, spelling variants, invalid ranges or broken references. This is reported as found; no errors were injected to make the cleaning look busier.

| Check category | Checks run | Affected before | Affected after |
|---|---|---|---|
| Duplicates | 9 | 0 | 0 |
| Missing values | 7 | 0 | 0 |
| Types | 3 | 0 | 0 |
| Dates | 2 | 0 | 0 |
| Category variants | 4 | 0 | 0 |
| Spelling | 2 | 0 | 0 |
| Numeric ranges | 5 | 0 | 0 |
| Plausibility | 4 | 0 | 0 |
| Identifiers | 3 | 0 | 0 |
| Broken references | 6 | 0 | 0 |
| Units / currency | 2 | 0 | 0 |
| Business rules | 10 | 0 | 0 |

| Table (raw rows) | Rows before | Collection | Documents after |
|---|---|---|---|
| customers | 200 | customers | 200 |
| products | 60 | products | 60 |
| orders | 600 | orders | 600 |
| reviews | 279 | reviews | 279 |
| customer_addresses / product_specs / order_items | 252 / 120 / 1143 | embedded | 252 / 120 / 1143 |

**Transformations actually applied** (counts are 0 where nothing needed changing): whitespace trimming, canonical spelling, duplicate removal by primary key (all 0 records changed); **type casting** of every text field to int / double / boolean / date; **restructuring** of addresses, specs and order lines into embedded arrays; the empty `delivered_date` string becomes an omitted field. Raw files in `data/raw/` are never modified.

**Do the checks actually work?** A zero result is only meaningful if the checks can fail. `scripts/03_test_validators.py` corrupts an in-memory copy of the raw data (duplicate customer, bad date, misspelt status, broken reference, negative quantity, wrong total, bad e-mail, etc.) and confirms the checks flag every injected defect:

```
{"D1": 1, "D2": 1, "S1": 1, "S5": 1, "DT1": 1, "R1": 1, "S2": 1, "N2": 1, "I1": 1, "R3": 1, "B4": 2, "N4": 1, "T2": 1, "I2": 1, "U1": 1}
All injected defects detected.
```

**Outlier investigation.** Order totals are right-skewed (median Rs 2,506.60; Tukey fence Rs 12,305.89); 36 orders lie above the fence, the largest being Rs 44,153.30. Inspection shows these are multi-line or multi-unit baskets of higher-priced goods that satisfy every arithmetic and business rule, so they are **retained**, not deleted. Business-rule checks include line total = qty x price x (1 − discount), subtotal = sum of lines, total = subtotal + shipping, shipping-fee rule, payment/status compatibility, review eligibility and order date >= signup date. After loading, MongoDB's own `$jsonSchema` validators accepted all documents (section 6).


## 6. MongoDB implementation

Scripts (run in order with `assignment1/run_all.ps1` or individually): `mongodb/01_setup_and_load.js` creates the database and four collections with `$jsonSchema` validators, loads the cleaned NDJSON with `insertMany` and builds indexes (unique email, unique sku, unique (order_id, product_id) on reviews, `orders(customer_id, order_date)`, `orders(status)`, multikey `orders(items.product_id)`, `products(category, price_inr)`, reviews by product/customer). Output (`outputs/01_setup_and_load.txt`):

```
customers: inserted 200 of 200 documents
products: inserted 60 of 60 documents
orders: inserted 600 of 600 documents
reviews: inserted 279 of 279 documents
--- collections and counts ---
products     60
orders       600
reviews      279
customers    200
--- indexes ---
products     _id_, category_1_price_inr_-1, sku_1
orders       _id_, customer_id_1_order_date_-1, status_1, items.product_id_1
reviews      _id_, product_id_1, customer_id_1, order_id_1_product_id_1
customers    _id_, email_1
```

All 1139 documents were accepted by the schema validators; collection counts equal the cleaned file counts.


## 6.1 Create, insert, update, delete (queries/02_crud_demo.js)

### E2. insertOne -- add a new (synthetic) customer with one embedded address

```
printjson(d.customers.insertOne({
  _id: 'C0201', full_name: 'Test Customer', email: 'test.customer201@example.com', tier: 'Regular',
  signup_date: new Date('2025-12-01T00:00:00Z'),
  addresses: [{ label: 'Home', line1: '1 Demo Road', city: 'Delhi', state: 'Delhi', pincode: '110001', is_default: true }]
}));
```

```
{ acknowledged: true, insertedId: 'C0201'
}
```

**Explanation.** Adds one customer document; the embedded address array is stored inside it, so no second insert/table is needed.  
**What the result means.** Insert is acknowledged; the document exists in the collection.

### E3. findOne -- read it back by _id

```
printjson(d.customers.findOne({ _id: 'C0201' }));
```

```
{ _id: 'C0201', full_name: 'Test Customer', email: 'test.customer201@example.com', tier: 'Regular', signup_date: ISODate('2025-12-01T00:00:00.000Z'), addresses: [ { label: 'Home', line1: '1 Demo Road', city: 'Delhi', state: 'Delhi', pincode: '110001', is_default: true } ]
}
```

**Explanation.** `findOne` returns the first match; filtering on `_id` is an index lookup.  
**What the result means.** Confirms the document round-trips with correct types (BSON Date).

### E4. Schema validation -- an invalid insert (tier "Platinum", 5-digit pincode) must be REJECTED

```
try {
  d.customers.insertOne({ _id: 'C0202', full_name: 'Bad Record', email: 'bad@example.com', tier: 'Platinum',
    signup_date: new Date('2025-12-01T00:00:00Z'),
    addresses: [{ label: 'Home', line1: 'x', city: 'Delhi', state: 'Delhi', pincode: '1100', is_default: true }] });
  print('UNEXPECTED: insert succeeded');
} catch (e) { print('Rejected as expected: code', e.code, '-', e.codeName); }
```

```
Rejected as expected: code 121 -
```

**Explanation.** Insert violating the collection's `$jsonSchema` (invalid tier, 4-digit pincode).  
**What the result means.** Error code 121 (DocumentValidationFailure): MongoDB enforces the allowed values documented in the data dictionary.

### E5. Unique index -- duplicate email must be REJECTED

```
try {
  d.customers.insertOne({ _id: 'C0203', full_name: 'Dup Email', email: 'test.customer201@example.com', tier: 'Regular',
    signup_date: new Date('2025-12-01T00:00:00Z'),
    addresses: [{ label: 'Home', line1: 'x', city: 'Delhi', state: 'Delhi', pincode: '110001', is_default: true }] });
  print('UNEXPECTED: insert succeeded');
} catch (e) { print('Rejected as expected: code', e.code, '-', e.codeName); }
```

```
Rejected as expected: code 11000 -
```

**Explanation.** Insert with an email that already exists.  
**What the result means.** Error code 11000 (duplicate key): the unique index on `email` enforces the uniqueness rule.

### E6. updateOne -- upgrade tier and add a second embedded address with $push

```
printjson(d.customers.updateOne({ _id: 'C0201' }, { $set: { tier: 'Silver' },
  $push: { addresses: { label: 'Work', line1: '2 Demo Lane', city: 'Delhi', state: 'Delhi', pincode: '110002', is_default: false } } }));
printjson(d.customers.findOne({ _id: 'C0201' }, { tier: 1, 'addresses.label': 1 }));
```

```
{ acknowledged: true, insertedId: null, matchedCount: 1, modifiedCount: 1, upsertedCount: 0
}
{ _id: 'C0201', tier: 'Silver', addresses: [ { label: 'Home' }, { label: 'Work' } ]
}
```

**Explanation.** `$set` changes a field; `$push` appends to the embedded `addresses` array.  
**What the result means.** `modifiedCount: 1`; the customer now has two embedded addresses.

### E7. insertMany -- two temporary products in one call, then deleteMany to clean up

```
printjson(d.products.insertMany([
  { _id: 'P9001', sku: 'SKU-9001', name: 'Demo Notebook', category: 'Books', brand: 'Demo', price_inr: 149.0, stock_units: 10, listed_on: new Date('2025-12-01T00:00:00Z'), is_active: true, specs: { pages: 100 } },
  { _id: 'P9002', sku: 'SKU-9002', name: 'Demo Pen', category: 'Books', brand: 'Demo', price_inr: 49.0, stock_units: 20, listed_on: new Date('2025-12-01T00:00:00Z'), is_active: true, specs: { pages: 1 } }
]).insertedIds);
print('products with brand "Demo":', d.products.countDocuments({ brand: 'Demo' }));
printjson(d.products.deleteMany({ brand: 'Demo' }));
```

```
{ '0': 'P9001', '1': 'P9002'
}
products with brand "Demo": 2
{ acknowledged: true, deletedCount: 2
}
```

**Explanation.** `insertMany` loads several documents in one call; `deleteMany` removes them again by filter.  
**What the result means.** Two products inserted and removed; product count returns to 60.

### E8. deleteOne -- remove the temporary customer; counts return to loaded values

```
printjson(d.customers.deleteOne({ _id: 'C0201' }));
print('customers =', d.customers.countDocuments({}), '| products =', d.products.countDocuments({}));
```

```
{ acknowledged: true, deletedCount: 1
}
customers = 200 | products = 60
```

**Explanation.** `deleteOne` removes the temporary customer.  
**What the result means.** Counts are back to 200 customers / 60 products, so the demo leaves the dataset unchanged.


## 6.2 Filters, projection, sorting, counts (queries/03_find_queries.js)

### F1. Basic filter -- products in category "Electronics" (count + first 3)

```
print('count =', d.products.countDocuments({ category: 'Electronics' }));
d.products.find({ category: 'Electronics' }, { name: 1, price_inr: 1 }).sort({ _id: 1 }).limit(3).forEach(printjson);
```

```
count = 10
{ _id: 'P0001', name: 'Voltra Earbuds', price_inr: 3299
}
{ _id: 'P0007', name: 'Zenix Power Bank', price_inr: 2349
}
{ _id: 'P0013', name: 'Voltra Smartwatch', price_inr: 9599
}
```

**Explanation.** Equality filter on `category` with `countDocuments`, then `find` with projection, sort and limit.  
**What the result means.** 10 Electronics products exist (verified independently from the raw CSV).

### F2. findOne -- a single customer by _id

```
printjson(d.customers.findOne({ _id: 'C0001' }));
```

```
{ _id: 'C0001', full_name: 'Rahul Bose', email: 'rahul.bose1@example.com', tier: 'Regular', signup_date: ISODate('2025-06-19T00:00:00.000Z'), addresses: [ { label: 'Home', line1: '210 Market Road', city: 'Kolkata', state: 'West Bengal', pincode: '700655', is_default: true } ]
}
```

**Explanation.** `findOne` by `_id` returns a whole customer including the embedded address.  
**What the result means.** One document, one read: the customer's addresses come with it.

### F3. Multiple conditions (AND) -- Delivered, UPI, total_amount_inr >= 20000, ordered in H2 2025

```
const f3 = { status: 'Delivered', 'payment.method': 'UPI', total_amount_inr: { $gte: 20000 },
             order_date: { $gte: new Date('2025-07-01T00:00:00Z'), $lt: new Date('2026-01-01T00:00:00Z') } };
print('count =', d.orders.countDocuments(f3));
d.orders.find(f3, { customer_id: 1, order_date: 1, total_amount_inr: 1 }).sort({ total_amount_inr: -1 }).limit(3).forEach(printjson);
```

```
count = 0
```

**Explanation.** Implicit AND of four conditions: status, embedded field `payment.method`, numeric range, date range.  
**What the result means.** 0 large UPI orders were delivered in the second half of 2025 (matches Python re-computation).

### F4. $or / $in -- orders that were Cancelled or Returned, paid by Credit Card or Debit Card

```
const f4 = { status: { $in: ['Cancelled', 'Returned'] }, 'payment.method': { $in: ['Credit Card', 'Debit Card'] } };
print('count =', d.orders.countDocuments(f4));
print('Cancelled OR Returned with total > 50000:', d.orders.countDocuments({ $or: [{ status: 'Cancelled' }, { status: 'Returned' }], total_amount_inr: { $gt: 50000 } }));
```

```
count = 36
Cancelled OR Returned with total > 50000: 0
```

**Explanation.** `$in` matches any value in a list; `$or` combines alternative conditions.  
**What the result means.** 36 cancelled/returned orders were paid by card.

### F5. Projection -- name, brand, price only (_id suppressed), cheapest 5 products

```
d.products.find({}, { _id: 0, name: 1, brand: 1, price_inr: 1 }).sort({ price_inr: 1, name: 1 }).limit(5).forEach(printjson);
```

```
{ name: 'Glowmark Hair Oil', brand: 'Glowmark', price_inr: 149
}
{ name: 'Herbaya Kajal', brand: 'Herbaya', price_inr: 149
}
{ name: 'Folio Short Stories Vol 1', brand: 'Folio', price_inr: 199
}
{ name: 'Kurtique Scarf', brand: 'Kurtique', price_inr: 199
}
{ name: 'Hearthly Lunch Box', brand: 'Hearthly', price_inr: 249
}
```

**Explanation.** Projection `{_id: 0, name: 1, ...}` returns only chosen fields; sort ascending on price with name as tie-breaker.  
**What the result means.** The five cheapest products (note two share a price: the second sort key makes the order deterministic).

### F6. Sorting (multi-key) + limit -- 5 most expensive Fashion products, then by name

```
d.products.find({ category: 'Fashion' }, { name: 1, price_inr: 1 }).sort({ price_inr: -1, name: 1 }).limit(5).forEach(printjson);
```

```
{ _id: 'P0015', name: 'Kurtique Running Shoes', price_inr: 4349
}
{ _id: 'P0009', name: 'Urbanweave Denim Jacket', price_inr: 1949
}
{ _id: 'P0003', name: 'Kurtique Cotton Kurta', price_inr: 1849
}
{ _id: 'P0051', name: 'Threadly Chinos', price_inr: 1749
}
{ _id: 'P0039', name: 'Kurtique Sling Bag', price_inr: 1699
}
```

**Explanation.** Compound sort: price descending, then name ascending; `limit(5)`.  
**What the result means.** The five dearest Fashion products.

### F7. countDocuments per order status (one call per status) and distinct()

```
['Placed', 'Shipped', 'Delivered', 'Cancelled', 'Returned'].forEach(s => print(s.padEnd(10), d.orders.countDocuments({ status: s })));
print('total orders =', d.orders.countDocuments({}), '| estimatedDocumentCount =', d.orders.estimatedDocumentCount());
print('distinct payment methods:', d.orders.distinct('payment.method').sort().join(', '));
print('distinct product categories:', d.products.distinct('category').sort().join(', '));
```

```
Placed     32
Shipped    37
Delivered  431
Cancelled  55
Returned   45
total orders = 600 | estimatedDocumentCount = 600
distinct payment methods: COD, Credit Card, Debit Card, Net Banking, UPI
distinct product categories: Beauty, Books, Electronics, Fashion, Home & Kitchen, Sports
```

**Explanation.** One `countDocuments` per status; `distinct` lists unique values.  
**What the result means.** Status counts sum to 600 = total orders; 5 payment methods and 6 categories, matching the data dictionary.

### F8. Dot notation on an embedded document -- orders shipped to Bengaluru, Karnataka

```
print('count =', d.orders.countDocuments({ 'shipping.city': 'Bengaluru', 'shipping.state': 'Karnataka' }));
```

```
count = 117
```

**Explanation.** Dot notation reaches fields of an embedded document.  
**What the result means.** 117 orders shipped to Bengaluru.

### F9. Array of embedded documents -- orders containing product P0055 (uses the multikey index)

```
print('count =', d.orders.countDocuments({ 'items.product_id': 'P0055' }));
```

```
count = 27
```

**Explanation.** Dot notation on an array of embedded documents matches if any element matches; the multikey index on `items.product_id` supports it.  
**What the result means.** 27 orders contain product P0055.

### F10. $elemMatch -- the SAME line item has quantity >= 3 AND discount_pct > 0

```
const f10 = { items: { $elemMatch: { quantity: { $gte: 3 }, discount_pct: { $gt: 0 } } } };
print('with $elemMatch (same line) =', d.orders.countDocuments(f10));
print('without $elemMatch (conditions may hit different lines) =', d.orders.countDocuments({ 'items.quantity': { $gte: 3 }, 'items.discount_pct': { $gt: 0 } }));
```

```
with $elemMatch (same line) = 44
without $elemMatch (conditions may hit different lines) = 67
```

**Explanation.** `$elemMatch` requires both conditions to hold in the same array element.  
**What the result means.** 44 orders have a single line with quantity >= 3 and a discount, versus 67 when the conditions may be satisfied by different lines: the second form over-counts.

### F11. $exists / missing field -- orders with no delivered_date, by status

```
print('orders without delivered_date =', d.orders.countDocuments({ delivered_date: { $exists: false } }));
printjson(d.orders.aggregate([{ $match: { delivered_date: { $exists: false } } }, { $group: { _id: '$status', n: { $sum: 1 } } }, { $sort: { _id: 1 } }]).toArray());
```

```
orders without delivered_date = 124
[ { _id: 'Cancelled', n: 55 }, { _id: 'Placed', n: 32 }, { _id: 'Shipped', n: 37 }
]
```

**Explanation.** `$exists: false` finds documents lacking the optional `delivered_date`.  
**What the result means.** 124 orders have no delivered date: exactly the Cancelled, Placed and Shipped orders, as the business rule requires.

### F12. Regex + array filter -- customers whose email starts with "aarav." and who have 2 saved addresses

```
print('count =', d.customers.countDocuments({ email: /^aarav\./, addresses: { $size: 2 } }));
```

```
count = 4
```

**Explanation.** Regex on a string field plus `$size` on an embedded array.  
**What the result means.** Customers named Aarav with two saved addresses.

### F13. Nested spec query -- Sports products with specs.weight_kg >= 5

```
d.products.find({ category: 'Sports', 'specs.weight_kg': { $gte: 5 } }, { _id: 1, name: 1, 'specs.weight_kg': 1 }).sort({ _id: 1 }).forEach(printjson);
```

```
{ _id: 'P0006', name: 'Fitora Yoga Mat', specs: { weight_kg: 5 }
}
{ _id: 'P0036', name: 'Stridex Resistance Bands', specs: { weight_kg: 5 }
}
{ _id: 'P0048', name: 'Stridex Gym Gloves', specs: { weight_kg: 5 }
}
{ _id: 'P0054', name: 'Fitora Shaker Bottle', specs: { weight_kg: 5 }
}
{ _id: 'P0060', name: 'Fitora Cycling Helmet', specs: { weight_kg: 5 }
}
```

**Explanation.** Querying a numeric key inside the flexible `specs` sub-document.  
**What the result means.** Only Sports products carry `weight_kg`, so other categories are not matched (schema flexibility).


## 6.3 Relationship-aware queries (queries/04_relationship_queries.js)

### L1. Many-to-one $lookup -- order O000005 with its customer (name, tier, city)

```
d.orders.aggregate([
  { $match: { _id: 'O000005' } },
  { $lookup: { from: 'customers', localField: 'customer_id', foreignField: '_id', as: 'customer' } },
  { $unwind: '$customer' },
  { $project: { _id: 1, status: 1, total_amount_inr: 1, 'customer.full_name': 1, 'customer.tier': 1, ship_city: '$shipping.city' } }
]).forEach(printjson);
```

```
{ _id: 'O000005', status: 'Delivered', total_amount_inr: 12943, customer: { full_name: 'Meera Saxena', tier: 'Regular' }, ship_city: 'Kolkata'
}
```

**Explanation.** `$lookup` joins `orders.customer_id` to `customers._id`; `$unwind` turns the 1-element array into an object; `$project` keeps chosen fields.  
**What the result means.** Many-to-one relationship resolved at query time: the order is shown with its customer's name and tier.

### L2. Many-to-many via embedded items -- revenue by product category (net of discount, Delivered orders only)

```
// order of stages: filter orders first (cheap, uses the status index) -> explode items -> join product -> group
d.orders.aggregate([
  { $match: { status: 'Delivered' } },
  { $unwind: '$items' },
  { $lookup: { from: 'products', localField: 'items.product_id', foreignField: '_id', as: 'p' } },
  { $unwind: '$p' },
  { $group: { _id: '$p.category', units: { $sum: '$items.quantity' }, order_lines: { $sum: 1 }, revenue_inr: { $sum: '$items.line_total_inr' } } },
  { $set: { revenue_inr: { $round: ['$revenue_inr', 2] } } },
  { $sort: { revenue_inr: -1 } }
]).forEach(printjson);
```

```
{ _id: 'Electronics', units: 179, order_lines: 131, revenue_inr: 544202.05
}
{ _id: 'Home & Kitchen', units: 196, order_lines: 140, revenue_inr: 447930.35
}
{ _id: 'Sports', units: 174, order_lines: 132, revenue_inr: 323518.15
}
{ _id: 'Fashion', units: 206, order_lines: 139, revenue_inr: 291187.25
}
{ _id: 'Beauty', units: 207, order_lines: 146, revenue_inr: 95929.05
}
{ _id: 'Books', units: 198, order_lines: 139, revenue_inr: 93475.45
}
```

**Explanation.** Stage order: `$match` Delivered first (shrinks the input), `$unwind` items (one doc per line), `$lookup` product, `$group` by category summing `line_total_inr`, `$set` rounds, `$sort`.  
**What the result means.** Revenue is net of discount and excludes shipping; Electronics dominates revenue. Totals reconciled to the raw CSV (see section 7).

### L3. One-to-many $lookup -- Gold customers with their order count and delivered spend (top 5 by spend)

```
d.customers.aggregate([
  { $match: { tier: 'Gold' } },
  { $lookup: { from: 'orders', localField: '_id', foreignField: 'customer_id', as: 'orders' } },
  { $project: { full_name: 1, orders_n: { $size: '$orders' },
      delivered_spend_inr: { $round: [{ $sum: { $map: { input: { $filter: { input: '$orders', as: 'o', cond: { $eq: ['$$o.status', 'Delivered'] } } }, as: 'x', in: '$$x.total_amount_inr' } } }, 2] } } },
  { $sort: { delivered_spend_inr: -1, _id: 1 } }, { $limit: 5 }
]).forEach(printjson);
```

```
{ _id: 'C0087', full_name: 'Saanvi Menon', orders_n: 7, delivered_spend_inr: 30083.6
}
{ _id: 'C0019', full_name: 'Ishaan Reddy', orders_n: 6, delivered_spend_inr: 18507.45
}
{ _id: 'C0072', full_name: 'Rohan Sharma', orders_n: 3, delivered_spend_inr: 17582.75
}
{ _id: 'C0151', full_name: 'Karan Reddy', orders_n: 2, delivered_spend_inr: 7368.65
}
{ _id: 'C0176', full_name: 'Arjun Nair', orders_n: 3, delivered_spend_inr: 5421.8
}
```

**Explanation.** `$lookup` pulls each Gold customer's orders (one-to-many); `$filter`/`$map`/`$sum` computes delivered spend inside the pipeline.  
**What the result means.** Top Gold customers by delivered spend, with their order counts.

### L4. Referenced reviews -- average rating per product, only products with >= 5 reviews (volume floor), top 5

```
d.reviews.aggregate([
  { $group: { _id: '$product_id', reviews: { $sum: 1 }, avg_rating: { $avg: '$rating' } } },
  { $match: { reviews: { $gte: 5 } } },
  { $lookup: { from: 'products', localField: '_id', foreignField: '_id', as: 'p' } },
  { $unwind: '$p' },
  { $project: { name: '$p.name', category: '$p.category', reviews: 1, avg_rating: { $round: ['$avg_rating', 2] } } },
  { $sort: { avg_rating: -1, reviews: -1, _id: 1 } }, { $limit: 5 }
]).forEach(printjson);
```

```
{ _id: 'P0047', reviews: 5, name: 'Inkwell History of Trade', category: 'Books', avg_rating: 5
}
{ _id: 'P0029', reviews: 5, name: 'Inkwell Career Guide', category: 'Books', avg_rating: 4.8
}
{ _id: 'P0020', reviews: 5, name: 'Nestora Storage Jar Set', category: 'Home & Kitchen', avg_rating: 4.6
}
{ _id: 'P0024', reviews: 5, name: 'Kinetic Cricket Bat', category: 'Sports', avg_rating: 4.6
}
{ _id: 'P0060', reviews: 5, name: 'Fitora Cycling Helmet', category: 'Sports', avg_rating: 4.6
}
```

**Explanation.** Group reviews by product, apply a **volume floor** (`reviews >= 5`) before ranking, then join product names.  
**What the result means.** Averages from only 5 reviews are fragile; the floor stops a product with one 5-star review topping the list.

### L5. Products never ordered (anti-join with $lookup on the multikey index)

```
d.products.aggregate([
  { $lookup: { from: 'orders', localField: '_id', foreignField: 'items.product_id', as: 'o', pipeline: [{ $limit: 1 }, { $project: { _id: 1 } }] } },
  { $match: { o: { $size: 0 } } },
  { $project: { name: 1, category: 1 } }
]).forEach(printjson);
print('(empty list above means every product has at least one order)');
```

```
(empty list above means every product has at least one order)
```

**Explanation.** Anti-join: `$lookup` with a sub-pipeline limited to 1 match, keep products whose match array is empty.  
**What the result means.** Empty result: every product has at least one order, so there is no dead catalogue item.

### L6. Orders by status: count, revenue and share of all orders

```
d.orders.aggregate([
  { $group: { _id: '$status', orders: { $sum: 1 }, total_inr: { $sum: '$total_amount_inr' } } },
  { $setWindowFields: { output: { all_orders: { $sum: '$orders', window: { documents: ['unbounded', 'unbounded'] } } } } },
  { $project: { orders: 1, total_inr: { $round: ['$total_inr', 2] }, share_pct: { $round: [{ $multiply: [{ $divide: ['$orders', '$all_orders'] }, 100] }, 1] } } },
  { $sort: { orders: -1 } }
]).forEach(printjson);
```

```
{ _id: 'Delivered', orders: 431, total_inr: 1801338.3, share_pct: 71.8
}
{ _id: 'Cancelled', orders: 55, total_inr: 219113.95, share_pct: 9.2
}
{ _id: 'Returned', orders: 45, total_inr: 193596.8, share_pct: 7.5
}
{ _id: 'Shipped', orders: 37, total_inr: 166620.15, share_pct: 6.2
}
{ _id: 'Placed', orders: 32, total_inr: 95607.35, share_pct: 5.3
}
```

**Explanation.** `$group` by status, `$setWindowFields` computes the grand total, share = orders / total.  
**What the result means.** Delivered orders form the large majority (see share_pct); Cancelled + Returned together are the leakage to watch.


## 7. Verification and reconciliation

Key MongoDB results were exported (`queries/05_export_results.js`) and independently recomputed from the **raw CSV files** with plain Python (`scripts/04_verify_outputs.py`), without MongoDB or the cleaned files:

```
PASS  count_customers: python=200  mongodb=200
PASS  count_products: python=60  mongodb=60
PASS  count_orders: python=600  mongodb=600
PASS  count_reviews: python=279  mongodb=279
PASS  embedded_items: python=1143  mongodb=1143
PASS  embedded_addresses: python=252  mongodb=252
PASS  status_counts: python={'Delivered': 431, 'Cancelled': 55, 'Returned': 45, 'Placed': 32, 'Shipped': 37}  mongodb={'Cancelled': 55, 'Shipped': 37, 'Delivered': 431, 'Placed': 32, 'Returned': 45}
PASS  f1_electronics: python=10  mongodb=10
PASS  f3: python=0  mongodb=0
PASS  f4: python=36  mongodb=36
PASS  f8_bengaluru: python=117  mongodb=117
PASS  f9_p0055: python=27  mongodb=27
PASS  f10_elemmatch: python=44  mongodb=44
PASS  f10_nonelem: python=67  mongodb=67
PASS  f11_no_delivered_date: python=124  mongodb=124
PASS  l2_category_revenue: python={'Home & Kitchen': {'units': 196, 'revenue_inr': 447930.35}, 'Electronics': {'units': 179, 'revenue_inr': 544202.05}, 'Books': {'units': 198, 'revenue_inr': 93475.45}, 'Beauty': {'units': 207, 're
PASS  total_order_value_inr: python=2476276.55  mongodb=2476276.55
PASS  l4_top: python=[('P0047', 5, 5.0), ('P0029', 5, 4.8), ('P0020', 5, 4.6), ('P0024', 5, 4.6), ('P0060', 5, 4.6)]  mongodb=[('P0047', 5, 5), ('P0029', 5, 4.8), ('P0020', 5, 4.6), ('P0024', 5, 4.6), ('P0060', 5, 4.6)]
INFO  sum of delivered line totals by category = 1796242.3
INFO  sum of delivered order total_amount (incl. shipping) = 1801338.3
INFO  delivered shipping fees = 5096.0  (difference between the two lines above should equal this)
RESULT 18/18 comparisons passed
```

The delivered revenue by category (line totals) plus delivered shipping fees equals the delivered order totals reported by the status query (L6); the difference between the first two INFO lines equals the third (delivered shipping fees), which reconciles the two aggregations.


## 8. Limitations and assumptions

- Data are synthetic; patterns (e.g. Electronics revenue dominance, rating distribution) come from generator rules and carry **no real-world inference**.
- Unit price equals the current catalogue price; a real system needs price history.
- One currency (INR), one financial year, ~600 orders: suitable for demonstration, not performance testing.
- Order totals include no tax breakdown; revenue figures are net of discount and exclude shipping unless stated.
- Review text is templated and reviews exist only for Delivered orders by design.
- Queries L4 (rating) use a 5-review floor; with so few reviews per product the averages are illustrative.
- Local MongoDB 8.0.4 Community (portable) was used; Atlas was not required for this assignment.


## 9. How to reproduce

```
# from repository root, PowerShell
python -m pip install pymongo matplotlib reportlab
# start MongoDB locally (portable zip) -- see assignment1/README.md
powershell -ExecutionPolicy Bypass -File assignment1/run_all.ps1
python assignment1/scripts/05_build_docs.py
```
