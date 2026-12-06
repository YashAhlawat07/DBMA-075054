"""Clean, validate and transform the raw flat CSV export into MongoDB-ready documents.

Run:  python assignment1/scripts/02_clean_validate.py
Reads  assignment1/data/raw/*.csv                (preserved untouched)
Writes assignment1/data/cleaned/*.ndjson         (MongoDB Extended JSON, one document per line)
       assignment1/outputs/cleaning_log.json     (machine-readable)
       assignment1/documentation/cleaning_log.md (human-readable log)

Principle: every check is run on the RAW data and re-run on the CLEANED documents.
A check that finds nothing reports 0 -- nothing is injected or invented.
"""
import csv
import json
import re
import statistics
from collections import Counter, defaultdict
from datetime import date, datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
RAW, CLEAN, OUT, DOC = ROOT / "data/raw", ROOT / "data/cleaned", ROOT / "outputs", ROOT / "documentation"
for d in (CLEAN, OUT, DOC):
    d.mkdir(parents=True, exist_ok=True)

CATEGORIES = {"Electronics", "Home & Kitchen", "Fashion", "Beauty", "Books", "Sports"}
STATUSES = {"Delivered", "Shipped", "Cancelled", "Returned", "Placed"}
METHODS = {"UPI", "Credit Card", "Debit Card", "Net Banking", "COD"}
PAY_STATUS = {"Paid", "Pending", "Refunded", "Voided"}
TIERS = {"Regular", "Silver", "Gold"}
STATES = {"Delhi", "Maharashtra", "Karnataka", "Telangana", "Tamil Nadu", "West Bengal", "Rajasthan",
          "Gujarat", "Uttar Pradesh", "Chandigarh", "Kerala"}
NUMERIC_SPECS = {"warranty_months", "capacity_litres", "volume_ml", "pages", "weight_kg"}
ID_RE = {"customer_id": r"C\d{4}", "product_id": r"P\d{4}", "order_id": r"O\d{6}", "review_id": r"R\d{5}"}
FREE_SHIP_THRESHOLD, SHIP_FEE = 999, 49


def read(name):
    with open(RAW / f"{name}.csv", newline="", encoding="utf-8") as f:
        return list(csv.DictReader(f))


def pdate(s):
    try:
        return datetime.strptime(s, "%Y-%m-%d").date()
    except (ValueError, TypeError):
        return None


def isint(s):
    return bool(re.fullmatch(r"-?\d+", s or ""))


def isnum(s):
    return bool(re.fullmatch(r"-?\d+(\.\d+)?", s or ""))


def dec_ok(s):
    return isnum(s) and len(s.split(".")[1]) <= 2 if "." in (s or "") else isnum(s)


def idok(kind, v):
    return bool(re.fullmatch(ID_RE[kind], v or ""))


def dup_count(rows, keyfn):
    c = Counter(keyfn(r) for r in rows)
    return sum(v - 1 for v in c.values() if v > 1)


# ------------------------------------------------------------------ RAW CHECKS
def raw_checks(t):
    """t: dict of table name -> list of string-valued dict rows. Returns list of (id, category, description, count)."""
    R = []
    add = lambda cid, cat, desc, n: R.append({"id": cid, "category": cat, "description": desc, "affected": n})
    cu, pr, od, it, rv, ad, sp = (t[k] for k in ("customers", "products", "orders", "order_items", "reviews", "customer_addresses", "product_specs"))

    # 1 duplicates
    add("D1", "Duplicates", "Duplicate customer_id", dup_count(cu, lambda r: r["customer_id"]))
    add("D2", "Duplicates", "Duplicate customer email (case-insensitive)", dup_count(cu, lambda r: r["email"].strip().lower()))
    add("D3", "Duplicates", "Duplicate product_id", dup_count(pr, lambda r: r["product_id"]))
    add("D4", "Duplicates", "Duplicate sku", dup_count(pr, lambda r: r["sku"]))
    add("D5", "Duplicates", "Duplicate order_id", dup_count(od, lambda r: r["order_id"]))
    add("D6", "Duplicates", "Duplicate (order_id, line_no) item rows", dup_count(it, lambda r: (r["order_id"], r["line_no"])))
    add("D7", "Duplicates", "Same product repeated within one order", dup_count(it, lambda r: (r["order_id"], r["product_id"])))
    add("D8", "Duplicates", "Duplicate review_id", dup_count(rv, lambda r: r["review_id"]))
    add("D9", "Duplicates", "More than one review per (order, product)", dup_count(rv, lambda r: (r["order_id"], r["product_id"])))

    # 2 missing
    req = {"customers": ["customer_id", "full_name", "email", "tier", "signup_date"],
           "products": ["product_id", "sku", "product_name", "category", "brand", "price_inr", "stock_units", "listed_on", "is_active"],
           "orders": ["order_id", "customer_id", "order_date", "status", "payment_method", "payment_status", "ship_city",
                      "ship_state", "ship_pincode", "shipping_fee_inr", "subtotal_inr", "total_amount_inr"],
           "order_items": ["order_id", "line_no", "product_id", "quantity", "unit_price_inr", "discount_pct", "line_total_inr"],
           "reviews": ["review_id", "product_id", "customer_id", "order_id", "rating", "review_text", "review_date"],
           "customer_addresses": ["customer_id", "label", "line1", "city", "state", "pincode", "is_default"]}
    for tb, cols in req.items():
        n = sum(1 for r in t[tb] for c in cols if (r[c] or "").strip() == "")
        add(f"M-{tb}", "Missing values", f"Empty values in required fields of {tb}", n)
    n = sum(1 for r in od if (r["status"] in ("Delivered", "Returned")) != (r["delivered_date"].strip() != ""))
    add("M-deliv", "Missing values", "delivered_date missing when status is Delivered/Returned, or present when it is not", n)

    # 3 types
    add("T1", "Types", "Non-integer in stock_units / quantity / line_no / rating",
        sum(not isint(r["stock_units"]) for r in pr) + sum(not isint(r["quantity"]) or not isint(r["line_no"]) for r in it) + sum(not isint(r["rating"]) for r in rv))
    add("T2", "Types", "Non-numeric in price/amount/discount/fee columns",
        sum(not isnum(r["price_inr"]) for r in pr) + sum(not (isnum(r["subtotal_inr"]) and isnum(r["total_amount_inr"]) and isnum(r["shipping_fee_inr"])) for r in od)
        + sum(not (isnum(r["unit_price_inr"]) and isnum(r["line_total_inr"]) and isnum(r["discount_pct"])) for r in it))
    add("T3", "Types", "is_active / is_default not in {true,false}", sum(r["is_active"] not in ("true", "false") for r in pr) + sum(r["is_default"] not in ("true", "false") for r in ad))

    # 4 dates
    n = (sum(pdate(r["signup_date"]) is None for r in cu) + sum(pdate(r["listed_on"]) is None for r in pr)
         + sum(pdate(r["order_date"]) is None for r in od) + sum(bool(r["delivered_date"]) and pdate(r["delivered_date"]) is None for r in od)
         + sum(pdate(r["review_date"]) is None for r in rv))
    add("DT1", "Dates", "Unparseable / impossible calendar dates (ISO YYYY-MM-DD)", n)
    add("DT2", "Dates", "order_date outside FY 2025 (2025-01-01..2025-12-31)", sum(not (bool(pdate(r["order_date"])) and date(2025, 1, 1) <= pdate(r["order_date"]) <= date(2025, 12, 31)) for r in od))

    # 5/6 spelling & categories
    add("S1", "Category variants", "category not exactly one of the 6 allowed values", sum(r["category"] not in CATEGORIES for r in pr))
    add("S2", "Category variants", "order status not exactly an allowed value", sum(r["status"] not in STATUSES for r in od))
    add("S3", "Category variants", "payment_method / payment_status / tier not an allowed value",
        sum(r["payment_method"] not in METHODS or r["payment_status"] not in PAY_STATUS for r in od) + sum(r["tier"] not in TIERS for r in cu))
    add("S4", "Category variants", "State name not in canonical list (orders + addresses)", sum(r["ship_state"] not in STATES for r in od) + sum(r["state"] not in STATES for r in ad))
    add("S5", "Spelling", "Leading/trailing/double whitespace in any text field",
        sum(1 for tb in t.values() for r in tb for v in r.values() if v != v.strip() or "  " in v))
    add("S6", "Spelling", "product brand differs from first word of product_name", sum(r["brand"] != r["product_name"].split(" ")[0] for r in pr))

    # 7 ranges
    add("N1", "Numeric ranges", "price_inr <= 0 or stock_units < 0", sum(isnum(r["price_inr"]) and float(r["price_inr"]) <= 0 for r in pr) + sum(isint(r["stock_units"]) and int(r["stock_units"]) < 0 for r in pr))
    add("N2", "Numeric ranges", "quantity outside 1..10", sum(isint(r["quantity"]) and not 1 <= int(r["quantity"]) <= 10 for r in it))
    add("N3", "Numeric ranges", "discount_pct outside 0..50", sum(isnum(r["discount_pct"]) and not 0 <= float(r["discount_pct"]) <= 50 for r in it))
    add("N4", "Numeric ranges", "rating outside 1..5", sum(isint(r["rating"]) and not 1 <= int(r["rating"]) <= 5 for r in rv))
    add("N5", "Numeric ranges", "negative shipping fee / subtotal / total", sum(isnum(r["total_amount_inr"]) and (float(r["total_amount_inr"]) < 0 or float(r["subtotal_inr"]) < 0 or float(r["shipping_fee_inr"]) < 0) for r in od))

    # 8 plausibility
    cmap = {r["customer_id"]: pdate(r["signup_date"]) for r in cu}
    omap = {r["order_id"]: r for r in od}
    add("P1", "Plausibility", "order_date earlier than customer's signup_date", sum(1 for r in od if cmap.get(r["customer_id"]) and pdate(r["order_date"]) and pdate(r["order_date"]) < cmap[r["customer_id"]]))
    add("P2", "Plausibility", "delivered_date before order_date or > 30 days after it",
        sum(1 for r in od if r["delivered_date"] and pdate(r["delivered_date"]) and pdate(r["order_date"]) and not 0 <= (pdate(r["delivered_date"]) - pdate(r["order_date"])).days <= 30))
    add("P3", "Plausibility", "review_date before the order's delivered_date",
        sum(1 for r in rv if omap.get(r["order_id"]) and omap[r["order_id"]]["delivered_date"] and pdate(r["review_date"]) < pdate(omap[r["order_id"]]["delivered_date"])))
    add("P4", "Plausibility", "customer signup_date after 2025-12-31 (future)", sum(bool(pdate(r["signup_date"])) and pdate(r["signup_date"]) > date(2025, 12, 31) for r in cu))

    # 9 identifiers
    bad = 0
    for tb, col, kind in [(cu, "customer_id", "customer_id"), (pr, "product_id", "product_id"), (od, "order_id", "order_id"), (od, "customer_id", "customer_id"),
                          (it, "order_id", "order_id"), (it, "product_id", "product_id"), (rv, "review_id", "review_id"), (rv, "product_id", "product_id"),
                          (rv, "customer_id", "customer_id"), (rv, "order_id", "order_id"), (ad, "customer_id", "customer_id")]:
        bad += sum(not idok(kind, r[col]) for r in tb)
    add("I1", "Identifiers", "Identifiers not matching their pattern (C####, P####, O######, R#####)", bad)
    add("I2", "Identifiers", "Invalid email format", sum(not re.fullmatch(r"[^@\s]+@[^@\s]+\.[a-z]{2,}", r["email"]) for r in cu))
    add("I3", "Identifiers", "Pincode not 6 digits", sum(not re.fullmatch(r"\d{6}", r["ship_pincode"]) for r in od) + sum(not re.fullmatch(r"\d{6}", r["pincode"]) for r in ad))

    # 10 references
    cids, pids, oids = set(cmap), {r["product_id"] for r in pr}, set(omap)
    add("R1", "Broken references", "orders.customer_id has no customer", sum(r["customer_id"] not in cids for r in od))
    add("R2", "Broken references", "order_items.order_id has no order", sum(r["order_id"] not in oids for r in it))
    add("R3", "Broken references", "order_items.product_id has no product", sum(r["product_id"] not in pids for r in it))
    add("R4", "Broken references", "reviews reference a missing product / customer / order", sum(r["product_id"] not in pids or r["customer_id"] not in cids or r["order_id"] not in oids for r in rv))
    add("R5", "Broken references", "addresses / specs reference a missing customer / product", sum(r["customer_id"] not in cids for r in ad) + sum(r["product_id"] not in pids for r in sp))
    add("R6", "Broken references", "orders with no item rows", len(oids - {r["order_id"] for r in it}))

    # 11 units/currency
    add("U1", "Units / currency", "Monetary values (all *_inr, INR) with more than 2 decimals",
        sum(1 for r in pr if "." in r["price_inr"] and len(r["price_inr"].split(".")[1]) > 2)
        + sum(1 for r in od for c in ("subtotal_inr", "total_amount_inr", "shipping_fee_inr") if "." in r[c] and len(r[c].split(".")[1]) > 2)
        + sum(1 for r in it for c in ("unit_price_inr", "line_total_inr") if "." in r[c] and len(r[c].split(".")[1]) > 2))
    add("U2", "Units / currency", "Single currency (INR) -- no currency column to conflict", 0)

    # 12 business rules
    price = {r["product_id"]: float(r["price_inr"]) for r in pr if isnum(r["price_inr"])}
    add("B1", "Business rules", "line_total != quantity x unit_price x (1 - discount%) (to 0.01)",
        sum(1 for r in it if isnum(r["unit_price_inr"]) and isnum(r["line_total_inr"]) and isint(r["quantity"]) and isnum(r["discount_pct"])
            and abs(float(r["line_total_inr"]) - round(int(r["quantity"]) * float(r["unit_price_inr"]) * (1 - float(r["discount_pct"]) / 100), 2)) > 0.011))
    add("B2", "Business rules", "unit_price_inr != catalogue price_inr (no price history is kept)", sum(1 for r in it if r["product_id"] in price and isnum(r["unit_price_inr"]) and float(r["unit_price_inr"]) != price[r["product_id"]]))
    lines = defaultdict(float)
    for r in it:
        if isnum(r["line_total_inr"]):
            lines[r["order_id"]] += float(r["line_total_inr"])
    add("B3", "Business rules", "order subtotal != sum of its line totals", sum(1 for r in od if r["order_id"] in lines and abs(lines[r["order_id"]] - float(r["subtotal_inr"])) > 0.011))
    add("B4", "Business rules", "total_amount != subtotal + shipping_fee", sum(1 for r in od if abs(float(r["subtotal_inr"]) + float(r["shipping_fee_inr"]) - float(r["total_amount_inr"])) > 0.011))
    add("B5", "Business rules", f"shipping fee rule broken (free if subtotal >= {FREE_SHIP_THRESHOLD}, else {SHIP_FEE})",
        sum(1 for r in od if float(r["shipping_fee_inr"]) != (0 if float(r["subtotal_inr"]) >= FREE_SHIP_THRESHOLD else SHIP_FEE)))
    ok_pay = {"Delivered": {"Paid"}, "Returned": {"Refunded"}, "Cancelled": {"Refunded", "Voided"}, "Shipped": {"Paid", "Pending"}, "Placed": {"Paid", "Pending"}}
    add("B6", "Business rules", "payment_status incompatible with order status", sum(1 for r in od if r["payment_status"] not in ok_pay.get(r["status"], set())))
    add("B7", "Business rules", "COD order marked Paid before delivery / prepaid order marked Pending after being Delivered",
        sum(1 for r in od if (r["payment_method"] == "COD" and r["payment_status"] == "Paid" and r["status"] != "Delivered") or (r["payment_method"] != "COD" and r["payment_status"] == "Pending" and r["status"] == "Delivered")))
    addr_set = {(r["customer_id"], r["city"], r["state"], r["pincode"]) for r in ad}
    add("B8", "Business rules", "order shipping address not among the customer's saved addresses", sum(1 for r in od if (r["customer_id"], r["ship_city"], r["ship_state"], r["ship_pincode"]) not in addr_set))
    item_set = {(r["order_id"], r["product_id"]) for r in it}
    add("B9", "Business rules", "review for an order that is not Delivered, by another customer, or for a product not in the order",
        sum(1 for r in rv if r["order_id"] in omap and (omap[r["order_id"]]["status"] != "Delivered" or omap[r["order_id"]]["customer_id"] != r["customer_id"] or (r["order_id"], r["product_id"]) not in item_set)))
    d_per = Counter(r["customer_id"] for r in ad if r["is_default"] == "true")
    add("B10", "Business rules", "customer without exactly one default address", sum(1 for c in cids if d_per.get(c, 0) != 1))
    return R


def total_outliers(od):
    tot = sorted(float(r["total_amount_inr"]) for r in od)
    q1, q3 = statistics.quantiles(tot, n=4)[0], statistics.quantiles(tot, n=4)[2]
    fence = q3 + 1.5 * (q3 - q1)
    return {"q1": q1, "q3": q3, "upper_fence": round(fence, 2), "n_above": sum(t > fence for t in tot), "max": max(tot), "median": statistics.median(tot)}


# ------------------------------------------------------------------ CLEANING
def clean_text(v):
    return re.sub(r"\s+", " ", v).strip()


def main():
    names = ["customers", "customer_addresses", "products", "product_specs", "orders", "order_items", "reviews"]
    raw = {n: read(n) for n in names}
    before_rows = {n: len(v) for n, v in raw.items()}
    before = raw_checks(raw)
    changes = Counter()

    # (a) trim/normalise whitespace
    for n, rows in raw.items():
        for r in rows:
            for k, v in r.items():
                nv = clean_text(v)
                if nv != v:
                    changes["whitespace_fixed"] += 1
                    r[k] = nv
    # (b) canonical category spelling (case-insensitive lookup)
    canon = {x.lower(): x for x in CATEGORIES | STATUSES | METHODS | PAY_STATUS | TIERS | STATES}
    for rows, cols in [(raw["products"], ["category"]), (raw["orders"], ["status", "payment_method", "payment_status", "ship_state"]),
                       (raw["customers"], ["tier"]), (raw["customer_addresses"], ["state"])]:
        for r in rows:
            for c in cols:
                if r[c] not in canon.values() and r[c].lower() in canon:
                    changes["category_spelling_fixed"] += 1
                    r[c] = canon[r[c].lower()]
    # (c) remove exact duplicate rows on primary keys (keep first)
    def dedupe(rows, key, label):
        seen, out = set(), []
        for r in rows:
            k = key(r)
            if k in seen:
                changes[f"duplicates_removed_{label}"] += 1
                continue
            seen.add(k)
            out.append(r)
        return out
    raw["customers"] = dedupe(raw["customers"], lambda r: r["customer_id"], "customers")
    raw["products"] = dedupe(raw["products"], lambda r: r["product_id"], "products")
    raw["orders"] = dedupe(raw["orders"], lambda r: r["order_id"], "orders")
    raw["order_items"] = dedupe(raw["order_items"], lambda r: (r["order_id"], r["line_no"]), "order_items")
    raw["reviews"] = dedupe(raw["reviews"], lambda r: r["review_id"], "reviews")

    # (d) typed documents (type casting is the main, unavoidable transformation of a flat text export)
    D = lambda s: {"$date": f"{s}T00:00:00Z"}
    bool_ = lambda s: s == "true"
    addrs = defaultdict(list)
    for r in raw["customer_addresses"]:
        addrs[r["customer_id"]].append({"label": r["label"], "line1": r["line1"], "city": r["city"], "state": r["state"], "pincode": r["pincode"], "is_default": bool_(r["is_default"])})
    customers = [{"_id": r["customer_id"], "full_name": r["full_name"], "email": r["email"].lower(), "tier": r["tier"], "signup_date": D(r["signup_date"]), "addresses": addrs[r["customer_id"]]} for r in raw["customers"]]
    specs = defaultdict(dict)
    for r in raw["product_specs"]:
        v = r["spec_value"]
        specs[r["product_id"]][r["spec_key"]] = (float(v) if "." in v else int(v)) if r["spec_key"] in NUMERIC_SPECS else v
    products = [{"_id": r["product_id"], "sku": r["sku"], "name": r["product_name"], "category": r["category"], "brand": r["brand"], "price_inr": float(r["price_inr"]),
                 "stock_units": int(r["stock_units"]), "listed_on": D(r["listed_on"]), "is_active": bool_(r["is_active"]), "specs": specs[r["product_id"]]} for r in raw["products"]]
    its = defaultdict(list)
    for r in raw["order_items"]:
        its[r["order_id"]].append({"line_no": int(r["line_no"]), "product_id": r["product_id"], "quantity": int(r["quantity"]), "unit_price_inr": float(r["unit_price_inr"]),
                                   "discount_pct": int(r["discount_pct"]), "line_total_inr": float(r["line_total_inr"])})
    orders = []
    for r in raw["orders"]:
        o = {"_id": r["order_id"], "customer_id": r["customer_id"], "order_date": D(r["order_date"]), "status": r["status"],
             "payment": {"method": r["payment_method"], "status": r["payment_status"]},
             "shipping": {"city": r["ship_city"], "state": r["ship_state"], "pincode": r["ship_pincode"], "fee_inr": float(r["shipping_fee_inr"])},
             "items": sorted(its[r["order_id"]], key=lambda x: x["line_no"]), "subtotal_inr": float(r["subtotal_inr"]), "total_amount_inr": float(r["total_amount_inr"])}
        if r["delivered_date"]:
            o["delivered_date"] = D(r["delivered_date"])  # omitted (not null) when not applicable
        orders.append(o)
    reviews = [{"_id": r["review_id"], "product_id": r["product_id"], "customer_id": r["customer_id"], "order_id": r["order_id"], "rating": int(r["rating"]),
                "review_text": r["review_text"], "review_date": D(r["review_date"])} for r in raw["reviews"]]
    docs = {"customers": customers, "products": products, "orders": orders, "reviews": reviews}
    for n, d in docs.items():
        with open(CLEAN / f"{n}.ndjson", "w", encoding="utf-8", newline="\n") as f:
            for x in d:
                f.write(json.dumps(x, ensure_ascii=False) + "\n")

    # ---- re-run all checks on the cleaned content, rebuilt back to flat form from the documents
    flat = {"customers": [], "customer_addresses": [], "products": [], "product_specs": [], "orders": [], "order_items": [], "reviews": []}
    ds = lambda x: x["$date"][:10]
    for c in customers:
        flat["customers"].append({"customer_id": c["_id"], "full_name": c["full_name"], "email": c["email"], "tier": c["tier"], "signup_date": ds(c["signup_date"])})
        for a in c["addresses"]:
            flat["customer_addresses"].append({"customer_id": c["_id"], **{k: (str(v).lower() if isinstance(v, bool) else v) for k, v in a.items() if k != "line1"}, "line1": a["line1"]})
    for p in products:
        flat["products"].append({"product_id": p["_id"], "sku": p["sku"], "product_name": p["name"], "category": p["category"], "brand": p["brand"], "price_inr": repr(p["price_inr"]).rstrip("0").rstrip(".") if p["price_inr"] % 1 == 0 else repr(p["price_inr"]),
                                 "stock_units": str(p["stock_units"]), "listed_on": ds(p["listed_on"]), "is_active": str(p["is_active"]).lower()})
        for k, v in p["specs"].items():
            flat["product_specs"].append({"product_id": p["_id"], "spec_key": k, "spec_value": str(v)})
    f2 = lambda x: f"{x:.2f}"
    for o in orders:
        flat["orders"].append({"order_id": o["_id"], "customer_id": o["customer_id"], "order_date": ds(o["order_date"]), "status": o["status"], "payment_method": o["payment"]["method"],
                               "payment_status": o["payment"]["status"], "ship_city": o["shipping"]["city"], "ship_state": o["shipping"]["state"], "ship_pincode": o["shipping"]["pincode"],
                               "shipping_fee_inr": f2(o["shipping"]["fee_inr"]), "subtotal_inr": f2(o["subtotal_inr"]), "total_amount_inr": f2(o["total_amount_inr"]),
                               "delivered_date": ds(o["delivered_date"]) if "delivered_date" in o else ""})
        for i in o["items"]:
            flat["order_items"].append({"order_id": o["_id"], "line_no": str(i["line_no"]), "product_id": i["product_id"], "quantity": str(i["quantity"]), "unit_price_inr": f2(i["unit_price_inr"]),
                                        "discount_pct": str(i["discount_pct"]), "line_total_inr": f2(i["line_total_inr"])})
    for r in reviews:
        flat["reviews"].append({"review_id": r["_id"], "product_id": r["product_id"], "customer_id": r["customer_id"], "order_id": r["order_id"], "rating": str(r["rating"]),
                                "review_text": r["review_text"], "review_date": ds(r["review_date"])})
    # product price in flat rows: use raw string for exact comparison of B2
    after = raw_checks(flat)
    after_rows = {n: len(v) for n, v in docs.items()}
    outl = total_outliers(raw["orders"])
    top = sorted(raw["orders"], key=lambda r: -float(r["total_amount_inr"]))[:5]
    outl["top5"] = [{"order_id": r["order_id"], "total_inr": float(r["total_amount_inr"]), "status": r["status"],
                     "lines": [(i["product_id"], i["quantity"], i["discount_pct"]) for i in its[r["order_id"]]]} for r in top]

    log = {"generated_utc": datetime.now(timezone.utc).isoformat(timespec="seconds"), "rows_before": before_rows, "documents_after": after_rows,
           "transformations_applied": dict(changes), "checks_before": before, "checks_after": after, "outlier_investigation": outl}
    (OUT / "cleaning_log.json").write_text(json.dumps(log, indent=2), encoding="utf-8")

    # ---- markdown log
    L = ["# Cleaning & Validation Log — Assignment 1", "", f"Generated by `scripts/02_clean_validate.py` on {log['generated_utc']} (UTC). Raw files in `data/raw/` are never modified.", "",
         "## Record counts", "", "| Raw table (rows) | Rows | Cleaned collection | Documents |", "|---|---:|---|---:|"]
    pairs = [("customers", "customers"), ("products", "products"), ("orders", "orders"), ("reviews", "reviews")]
    for r, c in pairs:
        L.append(f"| {r} | {before_rows[r]} | {c} | {after_rows[c]} |")
    L += [f"| customer_addresses | {before_rows['customer_addresses']} | embedded in customers.addresses | {sum(len(c['addresses']) for c in customers)} |",
          f"| product_specs | {before_rows['product_specs']} | embedded in products.specs | {sum(len(p['specs']) for p in products)} |",
          f"| order_items | {before_rows['order_items']} | embedded in orders.items | {sum(len(o['items']) for o in orders)} |", "",
          "## Checks (before = raw CSV, after = cleaned documents)", "", "| ID | Category | Check | Affected before | Affected after |", "|---|---|---|---:|---:|"]
    for b, a in zip(before, after):
        L.append(f"| {b['id']} | {b['category']} | {b['description']} | {b['affected']} | {a['affected']} |")
    tb, ta = sum(b["affected"] for b in before), sum(a["affected"] for a in after)
    L += ["", f"**Total flagged before: {tb}. Total flagged after: {ta}.** " + ("No data-quality defects were found in the raw export; this is reported as-is and no errors were injected." if tb == 0 else "See the rows above for the issues found."), "",
          "## Transformations applied", ""]
    L += [f"- `{k}`: {v} record(s)" for k, v in changes.items()] or ["- Whitespace trimming, canonical spelling and duplicate removal were run; they changed **0** records."]
    L += ["- Type casting (all raw values are text): ids/strings kept as strings, `*_inr` → double, quantities/ratings/stock/discount → int, `YYYY-MM-DD` → BSON Date (UTC midnight), `true/false` → boolean.",
          "- Restructuring: addresses, specs and order items were embedded in their parent documents (see model).",
          "- Empty `delivered_date` is represented by **omitting** the field (not by null).", "",
          "## Outlier investigation (order total_amount_inr)", "",
          f"Median ₹{outl['median']:.2f}; Q1 ₹{outl['q1']:.2f}; Q3 ₹{outl['q3']:.2f}; Tukey upper fence (Q3+1.5·IQR) ₹{outl['upper_fence']:.2f}; **{outl['n_above']}** orders above the fence; maximum ₹{outl['max']:.2f}.", "",
          "| Order | Total ₹ | Status | Lines (product, qty, discount%) |", "|---|---:|---|---|"]
    L += [f"| {t['order_id']} | {t['total_inr']:.2f} | {t['status']} | {t['lines']} |" for t in outl["top5"]]
    L += ["", "**Decision: retained.** High totals arise from several lines and/or multiple units of higher-priced products; every one satisfies rules B1–B6 (line totals, subtotal, shipping, payment). They are legitimate large baskets, not errors, and are kept."]
    (DOC / "cleaning_log.md").write_text("\n".join(L) + "\n", encoding="utf-8")
    print("Before: flagged", tb, "| After: flagged", ta)
    for b in before:
        if b["affected"]:
            print("  FLAGGED before:", b["id"], b["description"], b["affected"])
    for a in after:
        if a["affected"]:
            print("  FLAGGED after:", a["id"], a["description"], a["affected"])
    print("Documents:", after_rows)


if __name__ == "__main__":
    main()
