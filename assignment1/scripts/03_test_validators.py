"""Self-test of the validation checks: corrupt an in-memory COPY of the raw data and confirm each defect is detected.
(The raw files on disk are not touched.) This proves a '0 defects' result in the cleaning log is meaningful.

Run: python assignment1/scripts/03_test_validators.py
"""
import copy
import importlib.util
import json
from pathlib import Path

here = Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location("cv", here / "02_clean_validate.py")
cv = importlib.util.module_from_spec(spec)
spec.loader.exec_module(cv)

names = ["customers", "customer_addresses", "products", "product_specs", "orders", "order_items", "reviews"]
base = {n: cv.read(n) for n in names}
baseline = {c["id"]: c["affected"] for c in cv.raw_checks(base)}
assert sum(baseline.values()) == 0, "baseline raw data should be clean"

t = copy.deepcopy(base)
t["customers"].append(dict(t["customers"][0]))                                   # D1, D2
t["products"][0]["category"] = "electronics "                                    # S1, S5
t["orders"][0]["order_date"] = "2025-02-30"                                      # DT1
t["orders"][1]["customer_id"] = "C9999"                                          # R1
t["orders"][2]["status"] = "Delivred"                                            # S2
t["order_items"][0]["quantity"] = "-2"                                           # N2
t["order_items"][1]["product_id"] = "X1"                                         # I1, R3
t["orders"][3]["total_amount_inr"] = "1.00"                                      # B4
t["reviews"][0]["rating"] = "7"                                                  # N4
t["products"][1]["price_inr"] = "abc"                                            # T2
t["orders"][4]["delivered_date"] = ""                                            # may trigger M-deliv if delivered
t["customers"][1]["email"] = "bad-email"                                         # I2
t["orders"][5]["shipping_fee_inr"] = "0.123"                                     # U1, B5
res = {c["id"]: c["affected"] for c in cv.raw_checks(t)}
expect = ["D1", "D2", "S1", "S5", "DT1", "R1", "S2", "N2", "I1", "R3", "B4", "N4", "T2", "I2", "U1"]
out = {k: res[k] for k in expect}
missing = [k for k, v in out.items() if v == 0]
print(json.dumps(out))
print("All injected defects detected." if not missing else f"NOT DETECTED: {missing}")
raise SystemExit(1 if missing else 0)
