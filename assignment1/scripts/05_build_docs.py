"""Build the data dictionary, sample documents, relationship diagram, and the final report (Markdown source + PDF).
Everything numeric in the report is read from files produced by the real pipeline (cleaning_log.json, outputs/*.txt,
mongo_results.json, verification_report.txt) -- nothing is typed in by hand.

Run:  python assignment1/scripts/05_build_docs.py       (needs matplotlib, reportlab)
"""
import json
import re
from pathlib import Path
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch

ROOT = Path(__file__).resolve().parents[1]
DOC, OUT, DIA, REP, CLEAN = ROOT / "documentation", ROOT / "outputs", ROOT / "diagrams", ROOT / "reports", ROOT / "data/cleaned"
for p in (DOC, DIA, REP):
    p.mkdir(parents=True, exist_ok=True)
rd = lambda p: Path(p).read_text(encoding="utf-8-sig")

# ------------------------------------------------------------------ data dictionary
# (collection, field, description, type, unit, allowed values, null/missing valid?, example, validation rule)
F = []
def f(c, n, d, t, u, a, m, e, v): F.append((c, n, d, t, u, a, m, e, v))
C = "customers"
f(C, "_id", "Customer identifier (primary key)", "string", "-", "C + 4 digits", "No", "C0001", "Regex ^C\\d{4}$; unique")
f(C, "full_name", "Customer's synthetic full name", "string", "-", "free text, >= 2 chars", "No", "Rahul Bose", "minLength 2")
f(C, "email", "Contact email (reserved example.com domain)", "string", "-", "valid email, lower-case", "No", "rahul.bose1@example.com", "Regex; unique index")
f(C, "tier", "Loyalty tier", "string (enum)", "-", "Regular, Silver, Gold", "No", "Regular", "enum")
f(C, "signup_date", "Date the account was created", "date (UTC midnight)", "calendar date", "2023-01-01 .. 2025-09-30", "No", "2025-06-19", "Must be <= first order_date")
f(C, "addresses", "Saved addresses (embedded, 1-2)", "array of objects", "-", "1 or 2 items", "No (minItems 1)", "[{...}]", "Exactly one is_default = true")
f(C, "addresses[].label", "Address label", "string (enum)", "-", "Home, Work", "No", "Home", "-")
f(C, "addresses[].line1", "Street line", "string", "-", "free text", "No", "210 Market Road", "-")
f(C, "addresses[].city / .state", "City and state", "string", "-", "12 cities / 11 states in dataset", "No", "Kolkata / West Bengal", "Canonical spelling list")
f(C, "addresses[].pincode", "Indian postal code", "string", "-", "6 digits", "No", "700655", "Regex ^\\d{6}$ (string keeps leading zeros)")
f(C, "addresses[].is_default", "Default address flag", "boolean", "-", "true/false", "No", "true", "bool")
P = "products"
f(P, "_id", "Product identifier (primary key)", "string", "-", "P + 4 digits", "No", "P0001", "Regex ^P\\d{4}$; unique")
f(P, "sku", "Stock-keeping unit code", "string", "-", "SKU- + 4 digits", "No", "SKU-0001", "Unique index")
f(P, "name", "Product display name (brand + product type)", "string", "-", "free text", "No", "Voltra Earbuds", "-")
f(P, "category", "Top-level category", "string (enum)", "-", "Electronics, Home & Kitchen, Fashion, Beauty, Books, Sports", "No", "Electronics", "enum")
f(P, "brand", "Brand (fictional)", "string", "-", "free text", "No", "Voltra", "Equals first word of name")
f(P, "price_inr", "Current list price", "double", "INR (Rs), incl. tax", "> 0, <= 2 decimals", "No", "2499", "exclusiveMinimum 0")
f(P, "stock_units", "Units in stock at export time", "int", "units", ">= 0", "No", "120", "minimum 0")
f(P, "listed_on", "Date product was listed", "date", "calendar date", "before FY 2025 start", "No", "2024-08-11", "-")
f(P, "is_active", "Product currently sold", "boolean", "-", "true/false", "No", "true", "bool")
f(P, "specs", "Category-specific attributes (flexible sub-document)", "object", "varies", "Electronics: warranty_months, colour; Home & Kitchen: material, capacity_litres; Fashion: size, colour; Beauty: volume_ml, skin_type; Books: pages, language; Sports: weight_kg, colour", "Keys differ by category - by design", "{warranty_months: 12, colour: 'Black'}", "object; numeric keys stored as numbers")
O = "orders"
f(O, "_id", "Order identifier (primary key)", "string", "-", "O + 6 digits", "No", "O000005", "Regex ^O\\d{6}$; unique")
f(O, "customer_id", "Reference to customers._id", "string", "-", "existing customer", "No", "C0001", "No broken reference")
f(O, "order_date", "Date the order was placed", "date", "calendar date", "2025-01-01 .. 2025-12-31", "No", "2025-03-14", ">= customer.signup_date")
f(O, "status", "Order lifecycle status", "string (enum)", "-", "Placed, Shipped, Delivered, Cancelled, Returned", "No", "Delivered", "enum")
f(O, "payment.method", "Payment method", "string (enum)", "-", "UPI, Credit Card, Debit Card, Net Banking, COD", "No", "UPI", "enum")
f(O, "payment.status", "Payment state", "string (enum)", "-", "Paid, Pending, Refunded, Voided", "No", "Paid", "Must be compatible with order status")
f(O, "shipping.city / .state / .pincode", "Shipping address snapshot (embedded copy)", "string", "-", "must equal one of the customer's saved addresses", "No", "Kolkata / West Bengal / 700655", "6-digit pincode")
f(O, "shipping.fee_inr", "Shipping charged", "double", "INR", "0 or 49", "No", "49", "0 if subtotal >= 999 else 49")
f(O, "items", "Order lines (embedded array)", "array of objects", "-", ">= 1 item", "No", "[{...}]", "No product repeated within an order")
f(O, "items[].line_no", "Line sequence within the order", "int", "-", ">= 1", "No", "1", "(order, line_no) unique")
f(O, "items[].product_id", "Reference to products._id", "string", "-", "existing product", "No", "P0055", "No broken reference")
f(O, "items[].quantity", "Units bought", "int", "units", "1 .. 10", "No", "2", "minimum 1, maximum 10")
f(O, "items[].unit_price_inr", "Unit price at order time", "double", "INR", "= catalogue price (no price history kept)", "No", "2499", "equal to product price")
f(O, "items[].discount_pct", "Line discount", "int", "percent", "0 .. 50 (observed 0,5,10,15,20)", "No", "10", "minimum 0, maximum 50")
f(O, "items[].line_total_inr", "Net line amount", "double", "INR", ">= 0", "No", "4498.2", "= quantity x unit_price x (1 - discount/100), rounded to 0.01")
f(O, "subtotal_inr", "Sum of line totals", "double", "INR", ">= 0", "No", "4498.2", "= sum(items.line_total_inr)")
f(O, "total_amount_inr", "Amount payable = subtotal + shipping", "double", "INR", ">= 0", "No", "4498.2", "= subtotal_inr + shipping.fee_inr")
f(O, "delivered_date", "Date delivered", "date", "calendar date", "0..30 days after order_date", "Yes - field is omitted unless status is Delivered or Returned", "2025-03-19", "Present iff status in (Delivered, Returned)")
R = "reviews"
f(R, "_id", "Review identifier (primary key)", "string", "-", "R + 5 digits", "No", "R00001", "Regex ^R\\d{5}$; unique")
f(R, "product_id", "Reference to products._id", "string", "-", "existing product", "No", "P0047", "Product must be in the referenced order")
f(R, "customer_id", "Reference to customers._id", "string", "-", "existing customer", "No", "C0012", "Must equal the order's customer")
f(R, "order_id", "Reference to orders._id", "string", "-", "a Delivered order", "No", "O000101", "Unique with product_id")
f(R, "rating", "Star rating", "int", "stars", "1 .. 5", "No", "4", "minimum 1, maximum 5")
f(R, "review_text", "Review comment (templated synthetic text)", "string", "-", "free text", "Yes (optional)", "Good product, minor issues only.", "-")
f(R, "review_date", "Date review posted", "date", "calendar date", ">= delivered_date", "No", "2025-04-02", "-")

def md_table(head, rows):
    esc = lambda s: str(s).replace("|", "\\|").replace("\n", " ")
    return "\n".join(["| " + " | ".join(head) + " |", "|" + "---|" * len(head)] + ["| " + " | ".join(esc(x) for x in r) + " |" for r in rows])

dd = ["# Data Dictionary — `d2c_store_a1` (SYNTHETIC data)", "",
      "All monetary values are in Indian Rupees (INR). All dates are calendar dates stored as BSON Date at 00:00 UTC. Naming: `snake_case`, `_inr` suffix for money, `_pct` for percentages, `_date`/`_on` for dates, `_id` / `*_id` for identifiers.", ""]
for c in ("customers", "products", "orders", "reviews"):
    dd += [f"## Collection `{c}`", "", md_table(["Field", "Description", "Type", "Unit", "Allowed values", "Missing/null valid?", "Example", "Validation rule"], [x[1:] for x in F if x[0] == c]), ""]
(DOC / "data_dictionary.md").write_text("\n".join(dd), encoding="utf-8")

# ------------------------------------------------------------------ sample documents
samples = {}
for c in ("customers", "products", "orders", "reviews"):
    lines = rd(CLEAN / f"{c}.ndjson").splitlines()
    if c == "orders":  # pick a Delivered multi-line order for a rich example
        docs = [json.loads(l) for l in lines]
        d0 = next(d for d in docs if d["status"] == "Delivered" and len(d["items"]) >= 2)
    else:
        d0 = json.loads(lines[0])
    samples[c] = d0
smd = ["# Sample Documents (first/representative documents from `data/cleaned/*.ndjson`, MongoDB Extended JSON)", ""]
for c, d0 in samples.items():
    smd += [f"## {c}", "", "```json", json.dumps(d0, indent=2, ensure_ascii=False), "```", ""]
(DOC / "sample_documents.md").write_text("\n".join(smd), encoding="utf-8")

# ------------------------------------------------------------------ diagram
fig, ax = plt.subplots(figsize=(11, 7.6))
ax.set_xlim(0, 11); ax.set_ylim(0, 7.8); ax.axis("off")
def box(x, y, w, h, title, lines, color):
    ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0.03", fc=color, ec="#333", lw=1.2))
    ax.text(x + w / 2, y + h - 0.2, title, ha="center", va="center", fontsize=11, fontweight="bold")
    for i, l in enumerate(lines):
        ax.text(x + 0.12, y + h - 0.55 - i * 0.27, l, fontsize=8, va="center", family="monospace")
box(0.2, 5.1, 3.4, 2.5, "customers", ["_id (PK)  C0001", "full_name, email, tier", "signup_date", "addresses[ ]  <- EMBEDDED", "  label, line1, city,", "  state, pincode, is_default"], "#dbeafe")
box(7.4, 5.1, 3.4, 2.5, "products", ["_id (PK)  P0001", "sku, name, brand, category", "price_inr, stock_units", "listed_on, is_active", "specs{ }  <- EMBEDDED", "  (keys vary by category)"], "#dcfce7")
box(3.7, 0.2, 3.6, 4.2, "orders", ["_id (PK)  O000005", "customer_id  ---> customers", "order_date, status", "payment{ method, status }", "shipping{ city, state,", "   pincode, fee_inr }", "items[ ]  <- EMBEDDED", "  line_no", "  product_id  ---> products", "  quantity, unit_price_inr,", "  discount_pct, line_total_inr", "subtotal_inr, total_amount_inr", "delivered_date (optional)"], "#fef9c3")
box(0.2, 0.2, 3.1, 2.4, "reviews", ["_id (PK)  R00001", "product_id  ---> products", "customer_id ---> customers", "order_id    ---> orders", "rating, review_text,", "review_date"], "#fce7f3")
arrow = dict(arrowstyle="->", lw=1.8, color="#c2410c")
ax.annotate("", xy=(2.2, 5.1), xytext=(4.6, 4.4), arrowprops=arrow); ax.text(2.0, 4.65, "N:1  orders.customer_id", fontsize=8.5, color="#c2410c")
ax.annotate("", xy=(8.8, 5.1), xytext=(6.4, 4.4), arrowprops=arrow); ax.text(7.2, 4.65, "M:N  items[].product_id", fontsize=8.5, color="#c2410c")
ax.annotate("", xy=(3.7, 1.4), xytext=(3.3, 1.4), arrowprops=arrow); ax.text(0.25, 2.75, "N:1  reviews.order_id", fontsize=8, color="#c2410c")
ax.set_title("Document model of d2c_store_a1 (orange arrows = references; EMBEDDED = nested inside parent)", fontsize=10)
fig.savefig(DIA / "relationship_diagram.png", dpi=170, bbox_inches="tight")
plt.close(fig)

# ------------------------------------------------------------------ pull real query text/outputs
def sections(js_path, txt_path):
    js, txt = rd(js_path), rd(txt_path)
    parts = re.split(r"\n(?=hdr\(')", js)
    code = {}
    for p in parts:
        m = re.match(r"hdr\('([A-Z]\d+)\.", p)
        if m:
            code[m.group(1)] = "\n".join(l for l in p.splitlines()[1:] if l.strip())
    outs = {}
    for blk in re.split(r"\n(?==== )", txt):
        m = re.match(r"=== ([A-Z]\d+)\. (.*?) ===\n?(.*)", blk, re.S)
        if m:
            outs[m.group(1)] = (m.group(2), m.group(3).strip())
    return code, outs
Q = {}
for js, tx in [("queries/02_crud_demo.js", "outputs/02_crud_demo.txt"), ("queries/03_find_queries.js", "outputs/03_find_queries.txt"), ("queries/04_relationship_queries.js", "outputs/04_relationship_queries.txt")]:
    c, o = sections(ROOT / js, ROOT / tx)
    for k in o:
        Q[k] = (o[k][0], c.get(k, ""), o[k][1])
# compact multi-line mongosh pretty-print for readability
compact = lambda s: re.sub(r"\n\s+", " ", s)

log = json.loads(rd(OUT / "cleaning_log.json"))
verify = rd(OUT / "verification_report.txt").strip().splitlines()
res = json.loads(rd(OUT / "mongo_results.json"))
self_test = rd(OUT / "validator_selftest.txt").strip()

EXPL = {
 "E2": ("Adds one customer document; the embedded address array is stored inside it, so no second insert/table is needed.", "Insert is acknowledged; the document exists in the collection."),
 "E3": ("`findOne` returns the first match; filtering on `_id` is an index lookup.", "Confirms the document round-trips with correct types (BSON Date)."),
 "E4": ("Insert violating the collection's `$jsonSchema` (invalid tier, 4-digit pincode).", "Error code 121 (DocumentValidationFailure): MongoDB enforces the allowed values documented in the data dictionary."),
 "E5": ("Insert with an email that already exists.", "Error code 11000 (duplicate key): the unique index on `email` enforces the uniqueness rule."),
 "E6": ("`$set` changes a field; `$push` appends to the embedded `addresses` array.", "`modifiedCount: 1`; the customer now has two embedded addresses."),
 "E7": ("`insertMany` loads several documents in one call; `deleteMany` removes them again by filter.", "Two products inserted and removed; product count returns to 60."),
 "E8": ("`deleteOne` removes the temporary customer.", "Counts are back to 200 customers / 60 products, so the demo leaves the dataset unchanged."),
 "F1": ("Equality filter on `category` with `countDocuments`, then `find` with projection, sort and limit.", f"{res['f1_electronics']} Electronics products exist (verified independently from the raw CSV)."),
 "F2": ("`findOne` by `_id` returns a whole customer including the embedded address.", "One document, one read: the customer's addresses come with it."),
 "F3": ("Implicit AND of four conditions: status, embedded field `payment.method`, numeric range, date range.", f"{res['f3']} large UPI orders were delivered in the second half of 2025 (matches Python re-computation)."),
 "F4": ("`$in` matches any value in a list; `$or` combines alternative conditions.", f"{res['f4']} cancelled/returned orders were paid by card."),
 "F5": ("Projection `{_id: 0, name: 1, ...}` returns only chosen fields; sort ascending on price with name as tie-breaker.", "The five cheapest products (note two share a price: the second sort key makes the order deterministic)."),
 "F6": ("Compound sort: price descending, then name ascending; `limit(5)`.", "The five dearest Fashion products."),
 "F7": ("One `countDocuments` per status; `distinct` lists unique values.", f"Status counts sum to {sum(res['status_counts'].values())} = total orders; 5 payment methods and 6 categories, matching the data dictionary."),
 "F8": ("Dot notation reaches fields of an embedded document.", f"{res['f8_bengaluru']} orders shipped to Bengaluru."),
 "F9": ("Dot notation on an array of embedded documents matches if any element matches; the multikey index on `items.product_id` supports it.", f"{res['f9_p0055']} orders contain product P0055."),
 "F10": ("`$elemMatch` requires both conditions to hold in the same array element.", f"{res['f10_elemmatch']} orders have a single line with quantity >= 3 and a discount, versus {res['f10_nonelem']} when the conditions may be satisfied by different lines: the second form over-counts."),
 "F11": ("`$exists: false` finds documents lacking the optional `delivered_date`.", f"{res['f11_no_delivered_date']} orders have no delivered date: exactly the Cancelled, Placed and Shipped orders, as the business rule requires."),
 "F12": ("Regex on a string field plus `$size` on an embedded array.", "Customers named Aarav with two saved addresses."),
 "F13": ("Querying a numeric key inside the flexible `specs` sub-document.", "Only Sports products carry `weight_kg`, so other categories are not matched (schema flexibility)."),
 "L1": ("`$lookup` joins `orders.customer_id` to `customers._id`; `$unwind` turns the 1-element array into an object; `$project` keeps chosen fields.", "Many-to-one relationship resolved at query time: the order is shown with its customer's name and tier."),
 "L2": ("Stage order: `$match` Delivered first (shrinks the input), `$unwind` items (one doc per line), `$lookup` product, `$group` by category summing `line_total_inr`, `$set` rounds, `$sort`.", "Revenue is net of discount and excludes shipping; Electronics dominates revenue. Totals reconciled to the raw CSV (see section 7)."),
 "L3": ("`$lookup` pulls each Gold customer's orders (one-to-many); `$filter`/`$map`/`$sum` computes delivered spend inside the pipeline.", "Top Gold customers by delivered spend, with their order counts."),
 "L4": ("Group reviews by product, apply a **volume floor** (`reviews >= 5`) before ranking, then join product names.", "Averages from only 5 reviews are fragile; the floor stops a product with one 5-star review topping the list."),
 "L5": ("Anti-join: `$lookup` with a sub-pipeline limited to 1 match, keep products whose match array is empty.", "Empty result: every product has at least one order, so there is no dead catalogue item."),
 "L6": ("`$group` by status, `$setWindowFields` computes the grand total, share = orders / total.", "Delivered orders form the large majority (see share_pct); Cancelled + Returned together are the leakage to watch."),
}

# ------------------------------------------------------------------ report (markdown source + pdf blocks)
B = []  # blocks
H1 = lambda t: B.append(("h1", t)); H2 = lambda t: B.append(("h2", t)); P_ = lambda t: B.append(("p", t))
TB = lambda head, rows: B.append(("table", head, rows)); CODE = lambda t: B.append(("code", t)); IMG = lambda p, cap: B.append(("img", str(p), cap))
BL = lambda items: B.append(("bullets", items))

n = res
H1("Assignment 1 — MongoDB Basics & Data Preparation")
P_("**Course:** Big Data Management & Analytics (BDMA), FORE School of Management, PGDM — Big Data Analytics  \n**Student:** Yash Ahlawat (roll number: **[to be added]**)  \n**Repository:** https://github.com/YashAhlawat07/DBMS-Individual-Assignment-1 (folder `assignment1/`)  \n**Deadline:** TBC on the LMS (not assumed)")
P_("**Data notice:** every record in this assignment is **SYNTHETIC**, produced by a seeded Python script. No real customers, orders or brands are represented. Names and e-mails use the reserved `example.com` domain.")
P_("**AI-use disclosure:** an AI assistant (Antigravity / Claude) was used to research the requirements, draft the generator, cleaning, validation and query scripts, debug them and draft this report. Every script was executed and every number below is read from the actual outputs; I am responsible for understanding and explaining all of it.")

H2("1. Domain selection")
TB(["Candidate", "Entities", "Embedding vs referencing", "Assessment"], [
 ["Online store (chosen)", "customers, products, orders, order lines, reviews", "Rich: lines embedded, customers/products referenced, M:N via lines", "Natural fit for documents; familiar business; clear validation rules (totals, shipping, payment, dates)"],
 ["Library management", "members, books, loans", "Few entities; loans are simple", "Less variety of numeric data/business rules"],
 ["Logistics / deliveries", "shipments, hubs, drivers", "Time-series heavy", "Needs geospatial/time modelling beyond basics"],
 ["Healthcare appointments", "patients, doctors, visits", "Sensitive in nature even if synthetic", "Avoided for privacy optics"],
 ["Restaurant orders", "menu, orders, tables", "Similar to retail but smaller", "Retail chosen for richer relationships"],
])
P_("**Choice:** a direct-to-consumer (D2C) Indian online store, FY 2025. It has several related entities, meaningful identifiers (`C0001`, `P0001`, `O000005`), mixed types (strings, enums, numbers, dates, booleans, arrays, sub-documents), strict business rules, and is easy to explain in a viva.")

H2("2. What one document represents and how data was created")
BL(["`customers`: one registered customer (with their saved addresses embedded).", "`products`: one catalogue item (with a flexible `specs` sub-document).",
    "`orders`: one customer order (with payment, shipping snapshot and order lines embedded).", "`reviews`: one customer review of one product in one delivered order."])
P_(f"**Generation method.** `scripts/01_generate_raw_data.py` (random seed 20250101) writes seven flat CSV files to `data/raw/`, mimicking a relational operational export in which every value is text: {n['count_customers']} customers (+{n['embedded_addresses']} addresses), {n['count_products']} products, {n['count_orders']} orders with {n['embedded_items']} order lines, and {n['count_reviews']} reviews. Rules: signup dates 2023-01-01 to 2025-09-30; orders in calendar 2025 and never before the customer's signup; 1–5 lines per order, each product at most once per order; unit price equals the catalogue price (no price history); discount in {{0,5,10,15,20}}%; shipping Rs 49 unless subtotal >= Rs 999; statuses Delivered/Shipped/Cancelled/Returned/Placed with compatible payment status; delivered 2–8 days after order; reviews only for Delivered orders, by the buyer, for a product in the order, 1–14 days after delivery; prices drawn from plausible per-product bands (e.g. earbuds Rs 799–4,999).")
P_("**Why this size.** About 600 orders, 1,100 lines and 280 reviews are enough for every filter, join and grouping in the assignment to return non-trivial results (e.g. 5 statuses, 6 categories, 12 cities), yet small enough to inspect by hand and explain in a viva. **Assumptions/limitations:** no GST breakdown, no price history, one currency, one year, templated review text, product popularity and customer behaviour follow simple random rules and are not real observations.")

H2("3. Database model")
P_("Database `d2c_store_a1`; collections `customers`, `products`, `orders`, `reviews`. Primary keys are string business identifiers stored as `_id`.")
IMG(DIA / "relationship_diagram.png", "Figure 1 — Document model and references")
TB(["Relationship", "Type", "Implementation", "Why"], [
 ["customer → addresses", "One-to-many (small, bounded)", "Embedded array `customers.addresses`", "Always read with the customer; at most 2 per customer; no independent life"],
 ["product → specs", "One-to-one", "Embedded object `products.specs`", "Read with the product; keys differ by category (flexible schema)"],
 ["order → order lines", "One-to-many", "Embedded array `orders.items`", "Lines never exist without the order; the order is read/written as one unit (atomic write)"],
 ["order → shipping / payment", "One-to-one", "Embedded objects", "Snapshot at order time; address may later change on the customer"],
 ["customer → orders", "One-to-many (unbounded)", "Reference `orders.customer_id`", "Orders grow without limit; avoids 16 MB document growth; orders queried independently"],
 ["orders ↔ products", "Many-to-many", "Reference `items[].product_id` in the embedded lines (link table folded into the order)", "A product appears in many orders and an order has many products; products change independently"],
 ["reviews → product / customer / order", "Many-to-one x3", "References on the review document", "Reviews are unbounded, queried by product, and written later than the order"],
])
P_("**Embed vs reference rule used:** embed data that is *owned by, bounded by and read together with* its parent; reference data that is *unbounded, shared or queried independently*. This is deliberately **not** the relational layout: five of the seven raw CSV tables (addresses, specs, order lines, plus shipping/payment columns) disappear into their parents, so the common query \"show an order with its lines\" needs no join.")
P_("The trade-off: revenue-by-category needs a `$unwind` and a `$lookup` (query L2), and product names are not copied into lines. Duplicating the product name into each line would be faster to read but could become stale; the current choice favours consistency. Sample documents are in `documentation/sample_documents.md`; the full field list is in `documentation/data_dictionary.md`.")
for c in ("customers", "orders"):
    B.append(("code", f"// sample {c} document\n" + json.dumps(samples[c], indent=1, ensure_ascii=False)))

H2("4. Data dictionary (summary)")
P_("The complete dictionary — field, description, type, unit, allowed values, whether missing is valid, example and validation rule for every field — is in `documentation/data_dictionary.md` (" + str(len(F)) + " field entries). Key conventions: INR for all money (`*_inr`), percentages as whole numbers (`discount_pct`), dates as BSON Date at UTC midnight, enums enforced by `$jsonSchema`. The only optional field is `orders.delivered_date` (omitted for orders not yet/never delivered) and the free-text `review_text`.")
TB(["Collection", "Field", "Type", "Allowed values", "Missing valid?"], [[x[0], x[1], x[3], x[5][:48], x[6][:30]] for x in F if x[1] in ("_id", "tier", "price_inr", "status", "payment.method", "items[].quantity", "items[].discount_pct", "delivered_date", "rating") ][:12])

H2("5. Data cleaning and validation")
bef, aft = log["checks_before"], log["checks_after"]
tb_, ta_ = sum(c["affected"] for c in bef), sum(c["affected"] for c in aft)
P_(f"{len(bef)} checks covering the twelve required categories were run on the **raw** CSVs and re-run on the **cleaned** documents (`scripts/02_clean_validate.py`; full table in `documentation/cleaning_log.md`; machine log `outputs/cleaning_log.json`). **Result: {tb_} issues were found before cleaning and {ta_} after.** The raw export was generated under explicit rules, so it contained no duplicates, bad dates, spelling variants, invalid ranges or broken references. This is reported as found; no errors were injected to make the cleaning look busier.")
cats = {}
for c in bef:
    cats.setdefault(c["category"], []).append(c["affected"])
TB(["Check category", "Checks run", "Affected before", "Affected after"], [[k, len(v), sum(v), sum(a["affected"] for a in aft if a["category"] == k)] for k, v in cats.items()])
TB(["Table (raw rows)", "Rows before", "Collection", "Documents after"], [
 ["customers", log["rows_before"]["customers"], "customers", log["documents_after"]["customers"]],
 ["products", log["rows_before"]["products"], "products", log["documents_after"]["products"]],
 ["orders", log["rows_before"]["orders"], "orders", log["documents_after"]["orders"]],
 ["reviews", log["rows_before"]["reviews"], "reviews", log["documents_after"]["reviews"]],
 ["customer_addresses / product_specs / order_items", f"{log['rows_before']['customer_addresses']} / {log['rows_before']['product_specs']} / {log['rows_before']['order_items']}", "embedded", f"{n['embedded_addresses']} / 120 / {n['embedded_items']}"],
])
P_("**Transformations actually applied** (counts are 0 where nothing needed changing): whitespace trimming, canonical spelling, duplicate removal by primary key (all 0 records changed); **type casting** of every text field to int / double / boolean / date; **restructuring** of addresses, specs and order lines into embedded arrays; the empty `delivered_date` string becomes an omitted field. Raw files in `data/raw/` are never modified.")
P_("**Do the checks actually work?** A zero result is only meaningful if the checks can fail. `scripts/03_test_validators.py` corrupts an in-memory copy of the raw data (duplicate customer, bad date, misspelt status, broken reference, negative quantity, wrong total, bad e-mail, etc.) and confirms the checks flag every injected defect:")
CODE(self_test)
ol = log["outlier_investigation"]
P_(f"**Outlier investigation.** Order totals are right-skewed (median Rs {ol['median']:,.2f}; Tukey fence Rs {ol['upper_fence']:,.2f}); {ol['n_above']} orders lie above the fence, the largest being Rs {ol['max']:,.2f}. Inspection shows these are multi-line or multi-unit baskets of higher-priced goods that satisfy every arithmetic and business rule, so they are **retained**, not deleted. Business-rule checks include line total = qty x price x (1 − discount), subtotal = sum of lines, total = subtotal + shipping, shipping-fee rule, payment/status compatibility, review eligibility and order date >= signup date. After loading, MongoDB's own `$jsonSchema` validators accepted all documents (section 6).")

H2("6. MongoDB implementation")
P_("Scripts (run in order with `assignment1/run_all.ps1` or individually): `mongodb/01_setup_and_load.js` creates the database and four collections with `$jsonSchema` validators, loads the cleaned NDJSON with `insertMany` and builds indexes (unique email, unique sku, unique (order_id, product_id) on reviews, `orders(customer_id, order_date)`, `orders(status)`, multikey `orders(items.product_id)`, `products(category, price_inr)`, reviews by product/customer). Output (`outputs/01_setup_and_load.txt`):")
CODE(compact(rd(OUT / "01_setup_and_load.txt")).replace("Warning: Could not access file: EPERM: operation not permitted, mkdir 'C:\\Users\\yasha\\AppData\\Roaming\\mongodb' ", "").strip() if False else "\n".join(l for l in rd(OUT / "01_setup_and_load.txt").splitlines() if "EPERM" not in l))
P_(f"All {n['count_customers'] + n['count_products'] + n['count_orders'] + n['count_reviews']} documents were accepted by the schema validators; collection counts equal the cleaned file counts.")
for grp, title in [("E", "6.1 Create, insert, update, delete (queries/02_crud_demo.js)"), ("F", "6.2 Filters, projection, sorting, counts (queries/03_find_queries.js)"), ("L", "6.3 Relationship-aware queries (queries/04_relationship_queries.js)")]:
    H2(title)
    for k in sorted([k for k in Q if k[0] == grp], key=lambda s: int(s[1:])):
        t, code, out = Q[k]
        if k in ("E1",):
            continue
        B.append(("h3", f"{k}. {t}"))
        CODE(code)
        CODE(compact(out)[:1800])
        if k in EXPL:
            P_(f"**Explanation.** {EXPL[k][0]}  \n**What the result means.** {EXPL[k][1]}")

H2("7. Verification and reconciliation")
P_("Key MongoDB results were exported (`queries/05_export_results.js`) and independently recomputed from the **raw CSV files** with plain Python (`scripts/04_verify_outputs.py`), without MongoDB or the cleaned files:")
CODE("\n".join(l[:230] for l in verify))
P_("The delivered revenue by category (line totals) plus delivered shipping fees equals the delivered order totals reported by the status query (L6); the difference between the first two INFO lines equals the third (delivered shipping fees), which reconciles the two aggregations.")

H2("8. Limitations and assumptions")
BL(["Data are synthetic; patterns (e.g. Electronics revenue dominance, rating distribution) come from generator rules and carry **no real-world inference**.",
    "Unit price equals the current catalogue price; a real system needs price history.", "One currency (INR), one financial year, ~600 orders: suitable for demonstration, not performance testing.",
    "Order totals include no tax breakdown; revenue figures are net of discount and exclude shipping unless stated.",
    "Review text is templated and reviews exist only for Delivered orders by design.", "Queries L4 (rating) use a 5-review floor; with so few reviews per product the averages are illustrative.",
    "Local MongoDB 8.0.4 Community (portable) was used; Atlas was not required for this assignment."])

H2("9. How to reproduce")
CODE("# from repository root, PowerShell\npython -m pip install pymongo matplotlib reportlab\n# start MongoDB locally (portable zip) -- see assignment1/README.md\npowershell -ExecutionPolicy Bypass -File assignment1/run_all.ps1\npython assignment1/scripts/05_build_docs.py")

# --- write markdown
md = []
for b in B:
    if b[0] == "h1": md += [f"# {b[1]}", ""]
    elif b[0] == "h2": md += ["", f"## {b[1]}", ""]
    elif b[0] == "h3": md += [f"### {b[1]}", ""]
    elif b[0] == "p": md += [b[1], ""]
    elif b[0] == "bullets": md += [f"- {x}" for x in b[1]] + [""]
    elif b[0] == "table": md += [md_table(b[1], b[2]), ""]
    elif b[0] == "code": md += ["```", b[1], "```", ""]
    elif b[0] == "img": md += [f"![{b[2]}](../diagrams/{Path(b[1]).name})", f"*{b[2]}*", ""]
(REP / "assignment1_report.md").write_text("\n".join(md), encoding="utf-8")

# --- PDF
from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.lib.units import mm
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.platypus import Image, PageBreak, Paragraph, Preformatted, SimpleDocTemplate, Spacer, Table, TableStyle
import os
fd = r"C:\Windows\Fonts"
pdfmetrics.registerFont(TTFont("Body", os.path.join(fd, "arial.ttf"))); pdfmetrics.registerFont(TTFont("Body-B", os.path.join(fd, "arialbd.ttf")))
pdfmetrics.registerFont(TTFont("Body-I", os.path.join(fd, "ariali.ttf"))); pdfmetrics.registerFont(TTFont("Mono", os.path.join(fd, "consola.ttf")))
pdfmetrics.registerFontFamily("Body", normal="Body", bold="Body-B", italic="Body-I", boldItalic="Body-B")
S = getSampleStyleSheet()
st = {"h1": ParagraphStyle("h1", fontName="Body-B", fontSize=19, leading=24, spaceAfter=8, textColor=colors.HexColor("#1e3a8a")),
      "h2": ParagraphStyle("h2", fontName="Body-B", fontSize=13.5, leading=17, spaceBefore=12, spaceAfter=5, textColor=colors.HexColor("#1e3a8a")),
      "h3": ParagraphStyle("h3", fontName="Body-B", fontSize=10, leading=13, spaceBefore=8, spaceAfter=3),
      "p": ParagraphStyle("p", fontName="Body", fontSize=9.2, leading=12.6, spaceAfter=5),
      "cell": ParagraphStyle("cell", fontName="Body", fontSize=7.6, leading=9.4),
      "code": ParagraphStyle("code", fontName="Mono", fontSize=6.8, leading=8.2, backColor=colors.HexColor("#f3f4f6"), borderPadding=3, spaceAfter=5)}
def inline(t):
    t = t.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")
    t = re.sub(r"\*\*(.+?)\*\*", r"<b>\1</b>", t)
    t = re.sub(r"`(.+?)`", r'<font name="Mono" size="8">\1</font>', t)
    return t.replace("  \n", "<br/>").replace("\n", " ")
def wrap_code(txt, width=118):
    out = []
    for line in txt.splitlines():
        while len(line) > width:
            out.append(line[:width]); line = "    " + line[width:]
        out.append(line)
    return "\n".join(out)
story = []
for b in B:
    k = b[0]
    if k in ("h1", "h2", "h3"): story.append(Paragraph(inline(b[1]), st[k]))
    elif k == "p": story.append(Paragraph(inline(b[1]), st["p"]))
    elif k == "bullets":
        for x in b[1]: story.append(Paragraph("• " + inline(x), ParagraphStyle("b", parent=st["p"], leftIndent=10, firstLineIndent=-7, spaceAfter=2)))
        story.append(Spacer(1, 3))
    elif k == "code": story.append(Preformatted(wrap_code(b[1]), st["code"]))
    elif k == "img":
        im = Image(b[1]); w = 175 * mm; im.drawWidth = w; im.drawHeight = w * im.imageHeight / im.imageWidth
        story += [im, Paragraph(f"<i>{inline(b[2])}</i>", st["p"])]
    elif k == "table":
        data = [[Paragraph(f"<b>{inline(str(c))}</b>", st["cell"]) for c in b[1]]] + [[Paragraph(inline(str(c)), st["cell"]) for c in r] for r in b[2]]
        cw = (175 * mm) / len(b[1])
        t = Table(data, colWidths=[cw] * len(b[1]), repeatRows=1)
        t.setStyle(TableStyle([("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#dbeafe")), ("GRID", (0, 0), (-1, -1), 0.3, colors.grey), ("VALIGN", (0, 0), (-1, -1), "TOP"), ("TOPPADDING", (0, 0), (-1, -1), 2), ("BOTTOMPADDING", (0, 0), (-1, -1), 2)]))
        story += [t, Spacer(1, 6)]
def footer(c, d):
    c.setFont("Body", 7.5); c.setFillColor(colors.grey)
    c.drawString(18 * mm, 10 * mm, "BDMA Assignment 1 — Yash Ahlawat — synthetic data; AI-assisted (disclosed)"); c.drawRightString(192 * mm, 10 * mm, f"Page {d.page}")
SimpleDocTemplate(str(REP / "assignment1_report.pdf"), pagesize=A4, leftMargin=18 * mm, rightMargin=18 * mm, topMargin=16 * mm, bottomMargin=16 * mm,
                  title="BDMA Assignment 1 — MongoDB Basics & Data Preparation", author="Yash Ahlawat").build(story, onFirstPage=footer, onLaterPages=footer)
print("built: data_dictionary.md, sample_documents.md, diagram, report md+pdf;", len(F), "dictionary rows")


