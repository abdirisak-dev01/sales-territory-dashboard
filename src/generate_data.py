"""Create FICTIONAL sample data for the Sales Territory Dashboard.

Every company here is made up. The numbers follow simple patterns (growth, decline,
inactive accounts) so the analysis has something real to find. Same seed = same data.
Author: Abdirisak Omar
"""
import csv
import random
from datetime import date, timedelta
from pathlib import Path

SEED = 2027
AS_OF = date(2026, 12, 31)          # the "today" of the analysis
START = date(2025, 1, 1)            # 24 months of orders
DATA = Path(__file__).resolve().parent.parent / "data"

TERRITORIES = {  # name: overall trend per year (+0.25 = growing 25%)
    "North Metro": 0.18, "South Metro": 0.06, "East Metro": -0.12,
    "West Metro": 0.25, "Greater Minnesota": -0.04,
}
SEGMENTS = {  # name: (share of accounts, typical yearly spend in $)
    "Small Business": (0.34, 18_000), "Mid-Market": (0.24, 60_000), "Enterprise": (0.10, 220_000),
    "Education": (0.12, 75_000), "Government": (0.08, 95_000), "Healthcare": (0.12, 110_000),
}
CATEGORIES = ["Laptops & Devices", "Networking", "Cloud Services", "Security", "Software Licenses", "Printers & Accessories"]
REPS = ["R01", "R02", "R03", "R04", "R05"]  # sales reps by ID only
NAME_A = ["Lakeview", "Northstar", "Prairie", "Riverbend", "Pinecrest", "Bluewater", "Granite", "Maple", "Summit",
          "Cedar", "Ironwood", "Silverleaf", "Harbor", "Willow", "Aspen", "Falcon", "Meadow", "Copper", "Oakridge", "Redwing"]
NAME_B = {  # second word of the name, matched to the segment
    "Small Business": ["Dental Group", "Law Office", "Realty", "Printing", "Auto Group", "Bakery", "Insurance", "Media"],
    "Mid-Market": ["Logistics", "Manufacturing", "Foods", "Builders", "Engineering", "Supply Co", "Credit Union"],
    "Enterprise": ["Industries", "Financial", "Distribution", "Holdings", "Technologies"],
    "Education": ["School District", "Academy", "Community College", "Learning Center"],
    "Government": ["County Office", "City Services", "Public Works", "Water District"],
    "Healthcare": ["Clinic", "Health Partners", "Medical Center", "Family Care"],
}


def make_accounts(rng):
    names, accounts = set(), []
    seg_names = list(SEGMENTS)
    weights = [SEGMENTS[s][0] for s in seg_names]
    for i in range(1, 241):
        seg = rng.choices(seg_names, weights)[0]
        while True:
            name = f"{rng.choice(NAME_A)} {rng.choice(NAME_B[seg])}"
            if name not in names:
                names.add(name); break
        terr = rng.choice(list(TERRITORIES))
        accounts.append({
            "account_id": f"A{i:03d}", "account_name": name, "segment": seg, "territory": terr,
            "rep_id": REPS[list(TERRITORIES).index(terr)],
            "employees": int(rng.lognormvariate(4.2 if seg == "Small Business" else 6.0, 0.7)),
        })
    return accounts


def make_orders(rng, accounts):
    orders, n = [], 0
    days = (AS_OF - START).days
    for a in accounts:
        base = SEGMENTS[a["segment"]][1] * rng.uniform(0.5, 1.6)
        trend = TERRITORIES[a["territory"]] + rng.uniform(-0.25, 0.25)
        # how many product categories this account buys (cross-sell gaps live here)
        cats = rng.sample(CATEGORIES, rng.choice([1, 1, 2, 2, 3, 4, 5]))
        # some accounts go quiet: last order 6-14 months ago
        stop = AS_OF - timedelta(days=rng.randint(190, 420)) if rng.random() < 0.16 else AS_OF
        per_year = rng.randint(4, 14)
        for _ in range(per_year * 2):
            d = START + timedelta(days=rng.randint(0, days))
            if d > stop:
                continue
            years_in = (d - START).days / 365
            amount = base / per_year * (1 + trend) ** years_in * rng.uniform(0.6, 1.4)
            n += 1
            orders.append({"order_id": f"O{n:05d}", "account_id": a["account_id"], "order_date": d.isoformat(),
                           "category": rng.choice(cats), "amount": round(amount, 2)})
    orders.sort(key=lambda o: o["order_date"])
    return orders


def write(path, rows):
    with open(path, "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0]))
        w.writeheader(); w.writerows(rows)


if __name__ == "__main__":
    rng = random.Random(SEED)
    DATA.mkdir(exist_ok=True)
    accounts = make_accounts(rng)
    orders = make_orders(rng, accounts)
    write(DATA / "accounts.csv", accounts)
    write(DATA / "orders.csv", orders)
    print(f"{len(accounts)} accounts, {len(orders)} orders written to {DATA}")
