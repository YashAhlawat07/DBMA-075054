"""Independently re-compute key results from the RAW CSV files (no MongoDB, no cleaned files) and compare with
the numbers MongoDB returned (assignment1/outputs/mongo_results.json). Writes outputs/verification_report.txt.

Run after: 01..02 scripts, mongosh load, and queries/05_export_results.js
"""
import csv
import json
from collections import Counter, defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
rd = lambda n: list(csv.DictReader(open(ROOT / "data/raw" / f"{n}.csv", encoding="utf-8")))
cu, pr, od, it, rv, ad = (rd(n) for n in ("customers", "products", "orders", "order_items", "reviews", "customer_addresses"))
M = json.load(open(ROOT / "outputs/mongo_results.json"))
cat = {p["product_id"]: p["category"] for p in pr}
items_by = defaultdict(list)
for i in it:
    items_by[i["order_id"]].append(i)

E = {}
E["count_customers"], E["count_products"], E["count_orders"], E["count_reviews"] = len(cu), len(pr), len(od), len(rv)
E["embedded_items"], E["embedded_addresses"] = len(it), len(ad)
E["status_counts"] = dict(Counter(o["status"] for o in od))
E["f1_electronics"] = sum(p["category"] == "Electronics" for p in pr)
E["f3"] = sum(o["status"] == "Delivered" and o["payment_method"] == "UPI" and float(o["total_amount_inr"]) >= 20000 and o["order_date"] >= "2025-07-01" for o in od)
E["f4"] = sum(o["status"] in ("Cancelled", "Returned") and o["payment_method"] in ("Credit Card", "Debit Card") for o in od)
E["f8_bengaluru"] = sum(o["ship_city"] == "Bengaluru" for o in od)
E["f9_p0055"] = sum(any(i["product_id"] == "P0055" for i in items_by[o["order_id"]]) for o in od)
E["f10_elemmatch"] = sum(any(int(i["quantity"]) >= 3 and int(i["discount_pct"]) > 0 for i in items_by[o["order_id"]]) for o in od)
E["f10_nonelem"] = sum(any(int(i["quantity"]) >= 3 for i in items_by[o["order_id"]]) and any(int(i["discount_pct"]) > 0 for i in items_by[o["order_id"]]) for o in od)
E["f11_no_delivered_date"] = sum(o["delivered_date"] == "" for o in od)
status_of = {o["order_id"]: o["status"] for o in od}
rev = defaultdict(lambda: {"units": 0, "revenue_inr": 0.0})
for i in it:
    if status_of[i["order_id"]] == "Delivered":
        c = cat[i["product_id"]]
        rev[c]["units"] += int(i["quantity"])
        rev[c]["revenue_inr"] += float(i["line_total_inr"])
E["l2_category_revenue"] = {k: {"units": v["units"], "revenue_inr": round(v["revenue_inr"], 2)} for k, v in rev.items()}
E["total_order_value_inr"] = round(sum(float(o["total_amount_inr"]) for o in od), 2)
rat = defaultdict(list)
for r in rv:
    rat[r["product_id"]].append(int(r["rating"]))
top = sorted(((p, len(v), round(sum(v) / len(v), 2)) for p, v in rat.items() if len(v) >= 5), key=lambda x: (-x[2], -x[1], x[0]))[:5]
E["l4_top"] = [(p, n, a) for p, n, a in top]
M["l4_top"] = [(x["_id"], x["reviews"], x["avg_rating"]) for x in M["l4_top"]]

lines, bad = [], 0
for k, ev in E.items():
    mv = M[k]
    if k == "l2_category_revenue":
        ok = set(ev) == set(mv) and all(ev[c]["units"] == mv[c]["units"] and abs(ev[c]["revenue_inr"] - mv[c]["revenue_inr"]) < 0.02 for c in ev)
    elif k == "total_order_value_inr":
        ok = abs(ev - mv) < 0.02
    elif k == "l4_top":
        ok = [tuple(x) for x in ev] == [tuple(x) for x in mv]
    else:
        ok = ev == mv
    bad += not ok
    lines.append(f"{'PASS' if ok else 'FAIL'}  {k}: python={ev}  mongodb={mv}")
# reconciliation: category revenue + non-delivered order values vs overall
lines.append(f"INFO  sum of delivered line totals by category = {round(sum(v['revenue_inr'] for v in E['l2_category_revenue'].values()), 2)}")
lines.append(f"INFO  sum of delivered order total_amount (incl. shipping) = {round(sum(float(o['total_amount_inr']) for o in od if o['status']=='Delivered'), 2)}")
lines.append(f"INFO  delivered shipping fees = {round(sum(float(o['shipping_fee_inr']) for o in od if o['status']=='Delivered'), 2)}  (difference between the two lines above should equal this)")
lines.append(f"RESULT {len(E) - bad}/{len(E)} comparisons passed")
txt = "\n".join(lines)
(ROOT / "outputs/verification_report.txt").write_text(txt + "\n", encoding="utf-8")
print(txt)
raise SystemExit(1 if bad else 0)
