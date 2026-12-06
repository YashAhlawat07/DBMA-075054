"""Generate the SYNTHETIC raw dataset for Assignment 1 (Indian D2C online store, FY 2025).

All records are synthetic (seeded, reproducible). Nothing here is real customer data.
Output: flat CSV "operational export" files in assignment1/data/raw/ (all values text).
No data-quality defects are injected: the checks in 02_clean_validate.py report what they actually find.

Run:  python assignment1/scripts/01_generate_raw_data.py
"""
import csv
import random
from datetime import date, timedelta
from pathlib import Path

SEED = 20250101
RAW = Path(__file__).resolve().parents[1] / "data" / "raw"
RAW.mkdir(parents=True, exist_ok=True)
rng = random.Random(SEED)

N_CUSTOMERS, N_PRODUCTS, N_ORDERS = 200, 60, 600
FY_START, FY_END = date(2025, 1, 1), date(2025, 12, 31)

CITIES = [  # city, state, pincode prefix, weight
    ("Delhi", "Delhi", "110", 18), ("Mumbai", "Maharashtra", "400", 16),
    ("Bengaluru", "Karnataka", "560", 15), ("Hyderabad", "Telangana", "500", 10),
    ("Chennai", "Tamil Nadu", "600", 8), ("Kolkata", "West Bengal", "700", 7),
    ("Pune", "Maharashtra", "411", 8), ("Jaipur", "Rajasthan", "302", 4),
    ("Ahmedabad", "Gujarat", "380", 5), ("Lucknow", "Uttar Pradesh", "226", 3),
    ("Chandigarh", "Chandigarh", "160", 3), ("Kochi", "Kerala", "682", 3),
]
FIRST = ["Aarav", "Vivaan", "Aditya", "Ishaan", "Rohan", "Kabir", "Arjun", "Rahul", "Karan", "Dev",
         "Ananya", "Diya", "Saanvi", "Priya", "Neha", "Kavya", "Riya", "Meera", "Isha", "Tanvi"]
LAST = ["Sharma", "Verma", "Gupta", "Singh", "Patel", "Reddy", "Iyer", "Nair", "Mehta", "Das",
        "Khan", "Joshi", "Kapoor", "Malhotra", "Bose", "Chopra", "Agarwal", "Menon", "Rao", "Saxena"]
STREETS = ["MG Road", "Park Street", "Lake View Road", "Station Road", "Gandhi Nagar", "Nehru Place",
           "Civil Lines", "Residency Road", "Ring Road", "Market Road"]

# category -> (brands, price range INR, spec keys)
CATALOG = {
    "Electronics": (["Zenix", "Voltra", "Pixelon"], (499, 24999), ["warranty_months", "colour"]),
    "Home & Kitchen": (["Hearthly", "Cookwise", "Nestora"], (199, 5999), ["material", "capacity_litres"]),
    "Fashion": (["Urbanweave", "Threadly", "Kurtique"], (299, 3499), ["size", "colour"]),
    "Beauty": (["Glowmark", "Herbaya", "Petalia"], (99, 1499), ["volume_ml", "skin_type"]),
    "Books": (["Bluepage", "Inkwell", "Folio"], (99, 899), ["pages", "language"]),
    "Sports": (["Stridex", "Fitora", "Kinetic"], (249, 7999), ["weight_kg", "colour"]),
}
# category -> list of (product noun, min price INR, max price INR): plausible Indian retail price bands per product type
NOUNS = {
    "Electronics": [("Earbuds", 799, 4999), ("Power Bank", 899, 2999), ("Smartwatch", 1999, 9999), ("Bluetooth Speaker", 999, 5999), ("USB Hub", 499, 1999),
                    ("Webcam", 1299, 4499), ("Keyboard", 699, 3999), ("Mouse", 399, 2499), ("Tablet Stand", 499, 1499), ("Desk Lamp", 599, 2499)],
    "Home & Kitchen": [("Pressure Cooker", 1299, 3499), ("Water Bottle", 199, 799), ("Mixer Grinder", 2499, 5999), ("Storage Jar Set", 299, 1199), ("Non-stick Pan", 499, 1799),
                       ("Cutlery Set", 399, 1499), ("Bedsheet", 499, 2499), ("Air Fryer", 3999, 8999), ("Kettle", 699, 1999), ("Lunch Box", 249, 899)],
    "Fashion": [("Cotton Kurta", 499, 1999), ("Denim Jacket", 1499, 3499), ("Running Shoes", 999, 4499), ("Backpack", 599, 2499), ("Polo T-Shirt", 399, 1299),
                ("Leggings", 299, 999), ("Sling Bag", 399, 1799), ("Hoodie", 799, 2499), ("Chinos", 799, 2299), ("Scarf", 199, 799)],
    "Beauty": [("Face Wash", 149, 499), ("Moisturiser", 199, 899), ("Sunscreen", 249, 799), ("Hair Oil", 149, 599), ("Lip Balm", 99, 349),
               ("Shampoo", 199, 699), ("Face Serum", 399, 1499), ("Body Lotion", 199, 699), ("Kajal", 99, 399), ("Face Mask", 149, 599)],
    "Books": [("Business Analytics Primer", 399, 899), ("Indian Economy Notes", 299, 799), ("Novel: Monsoon Letters", 199, 499), ("Cookbook: Home Tiffin", 299, 699), ("Career Guide", 249, 599),
              ("Statistics Made Simple", 349, 799), ("Short Stories Vol 1", 149, 399), ("History of Trade", 299, 699), ("Poetry Collection", 149, 349), ("Finance Basics", 299, 699)],
    "Sports": [("Yoga Mat", 399, 1499), ("Dumbbell Set", 999, 4999), ("Skipping Rope", 149, 599), ("Cricket Bat", 1299, 7999), ("Football", 399, 1799),
               ("Resistance Bands", 299, 1199), ("Badminton Racket", 499, 3499), ("Gym Gloves", 249, 899), ("Shaker Bottle", 199, 699), ("Cycling Helmet", 799, 2999)],
}
SPEC_VALUES = {
    "warranty_months": lambda: str(rng.choice([6, 12, 24])), "colour": lambda: rng.choice(["Black", "White", "Blue", "Red", "Grey"]),
    "material": lambda: rng.choice(["Steel", "Glass", "Plastic", "Cotton"]), "capacity_litres": lambda: str(rng.choice([1, 2, 3, 5])),
    "size": lambda: rng.choice(["S", "M", "L", "XL"]), "volume_ml": lambda: str(rng.choice([50, 100, 200, 500])),
    "skin_type": lambda: rng.choice(["Dry", "Oily", "Normal", "All"]), "pages": lambda: str(rng.randrange(120, 520, 8)),
    "language": lambda: rng.choice(["English", "Hindi"]), "weight_kg": lambda: str(rng.choice([0.5, 1, 2, 5, 10])),
}
REVIEW_TEXT = {5: ["Excellent quality, worth the price.", "Exactly as described. Very happy."],
               4: ["Good product, minor issues only.", "Works well. Delivery was on time."],
               3: ["Average. Okay for the price.", "Does the job, nothing special."],
               2: ["Quality below expectation.", "Stopped working properly after a few weeks."],
               1: ["Poor quality. Not recommended.", "Did not match the description."]}


def rand_date(a, b):
    return a + timedelta(days=rng.randrange((b - a).days + 1))


def pincode(prefix):
    return prefix + f"{rng.randrange(1000):03d}"


def write(name, header, rows):
    with open(RAW / name, "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(header)
        w.writerows(rows)
    print(f"  {name}: {len(rows)} rows")


def main():
    # ---- products ----
    products, specs_rows = [], []
    pid = 0
    cats = list(CATALOG)
    for i in range(N_PRODUCTS):
        cat = cats[i % len(cats)]
        brands, _, spec_keys = CATALOG[cat]
        noun, lo, hi = NOUNS[cat][(i // len(cats)) % 10]
        pid += 1
        price = int(round(rng.uniform(lo, hi) / 50) * 50 - 1)  # price points like 499, 1299
        price = min(max(price, lo), hi)
        stock = rng.randrange(0, 400)
        pcode = f"P{pid:04d}"
        products.append([pcode, f"SKU-{pid:04d}", f"{rng.choice(brands)} {noun}", cat, rng.choice(brands), price,
                         stock, (FY_START - timedelta(days=rng.randrange(30, 700))).isoformat(), "true"])
        for k in spec_keys:
            specs_rows.append([pcode, k, SPEC_VALUES[k]()])
    # brand column must equal the brand embedded in name: rebuild consistently
    for p in products:
        p[4] = p[2].split(" ")[0]
    write("products.csv", ["product_id", "sku", "product_name", "category", "brand", "price_inr", "stock_units", "listed_on", "is_active"], products)
    write("product_specs.csv", ["product_id", "spec_key", "spec_value"], specs_rows)
    price_of = {p[0]: p[5] for p in products}

    # ---- customers + addresses ----
    cust, addr = [], []
    used_emails = set()
    weights = [c[3] for c in CITIES]
    for i in range(1, N_CUSTOMERS + 1):
        cid = f"C{i:04d}"
        fn, ln = rng.choice(FIRST), rng.choice(LAST)
        email = f"{fn.lower()}.{ln.lower()}{i}@example.com"  # unique by construction; example.com is reserved
        used_emails.add(email)
        signup = rand_date(date(2023, 1, 1), date(2025, 9, 30))
        tier = rng.choices(["Regular", "Silver", "Gold"], [70, 22, 8])[0]
        cust.append([cid, f"{fn} {ln}", email, tier, signup.isoformat()])
        n_addr = rng.choices([1, 2], [75, 25])[0]
        home = rng.choices(CITIES, weights)[0]
        for a in range(n_addr):
            c = home if a == 0 else rng.choices(CITIES, weights)[0]
            addr.append([cid, "Home" if a == 0 else "Work", f"{rng.randrange(1, 300)} {rng.choice(STREETS)}",
                         c[0], c[1], pincode(c[2]), "true" if a == 0 else "false"])
    write("customers.csv", ["customer_id", "full_name", "email", "tier", "signup_date"], cust)
    write("customer_addresses.csv", ["customer_id", "label", "line1", "city", "state", "pincode", "is_default"], addr)
    signup_of = {c[0]: date.fromisoformat(c[4]) for c in cust}
    addr_of = {}
    for a in addr:
        addr_of.setdefault(a[0], []).append(a)

    # ---- orders + items + reviews ----
    orders, items, reviews = [], [], []
    rid = 0
    # heavier buyers: Pareto-ish customer weights
    cust_w = [1 / (1 + (i % 17)) ** 0.7 for i in range(N_CUSTOMERS)]
    for oi in range(1, N_ORDERS + 1):
        cid = rng.choices([c[0] for c in cust], cust_w)[0]
        odate = rand_date(max(FY_START, signup_of[cid]), FY_END)
        status = rng.choices(["Delivered", "Shipped", "Cancelled", "Returned", "Placed"], [74, 5, 9, 7, 5])[0]
        if odate > FY_END - timedelta(days=10) and status == "Delivered":
            status = rng.choice(["Shipped", "Placed"])  # recent orders cannot already be delivered
        method = rng.choices(["UPI", "Credit Card", "Debit Card", "Net Banking", "COD"], [40, 18, 14, 8, 20])[0]
        if status == "Delivered" or status == "Returned":
            pay = "Paid" if status == "Delivered" else "Refunded"
        elif status == "Cancelled":
            pay = "Voided" if method == "COD" else "Refunded"
        elif status == "Shipped":
            pay = "Pending" if method == "COD" else "Paid"
        else:
            pay = "Pending" if method == "COD" else "Paid"
        n_lines = rng.choices([1, 2, 3, 4, 5], [45, 30, 15, 7, 3])[0]
        chosen = rng.sample([p[0] for p in products], n_lines)
        subtotal = 0.0
        oid = f"O{oi:06d}"
        for ln_no, pc in enumerate(chosen, 1):
            qty = rng.choices([1, 2, 3, 4], [70, 20, 7, 3])[0]
            disc = rng.choices([0, 5, 10, 15, 20], [50, 15, 15, 10, 10])[0]
            lt = round(qty * price_of[pc] * (1 - disc / 100), 2)
            subtotal += lt
            items.append([oid, ln_no, pc, qty, price_of[pc], disc, f"{lt:.2f}"])
        subtotal = round(subtotal, 2)
        ship_fee = 0 if subtotal >= 999 else 49
        total = round(subtotal + ship_fee, 2)
        a = rng.choice(addr_of[cid])
        delivered = ""
        if status in ("Delivered", "Returned"):
            delivered = (odate + timedelta(days=rng.randrange(2, 9))).isoformat()
        orders.append([oid, cid, odate.isoformat(), status, method, pay, a[3], a[4], a[5],
                       ship_fee, f"{subtotal:.2f}", f"{total:.2f}", delivered])
        if status == "Delivered":
            for pc in chosen:
                if rng.random() < 0.35:
                    rid += 1
                    rating = rng.choices([5, 4, 3, 2, 1], [38, 32, 16, 8, 6])[0]
                    rdate = date.fromisoformat(delivered) + timedelta(days=rng.randrange(1, 15))
                    reviews.append([f"R{rid:05d}", pc, cid, oid, rating, rng.choice(REVIEW_TEXT[rating]), rdate.isoformat()])
    write("orders.csv", ["order_id", "customer_id", "order_date", "status", "payment_method", "payment_status",
                         "ship_city", "ship_state", "ship_pincode", "shipping_fee_inr", "subtotal_inr", "total_amount_inr", "delivered_date"], orders)
    write("order_items.csv", ["order_id", "line_no", "product_id", "quantity", "unit_price_inr", "discount_pct", "line_total_inr"], items)
    write("reviews.csv", ["review_id", "product_id", "customer_id", "order_id", "rating", "review_text", "review_date"], reviews)
    print("Done (seed %d)." % SEED)


if __name__ == "__main__":
    main()
