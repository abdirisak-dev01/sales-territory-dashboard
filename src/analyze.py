"""Sales Territory Dashboard: load the data into SQLite, run the SQL, score every account.

Score (0-100) = how much a sales rep should call this account next:
  50 pts  value      (where its 2-year spend ranks among all accounts)
  30 pts  risk       (gone quiet 180+ days = full 30; otherwise how much its spend dropped)
  20 pts  whitespace (product categories it does not buy yet, out of 6)
Action: Win back (quiet 180+ days) > Save (spend down 20%+) > Cross-sell (buys 2 or fewer categories) > Grow.
Author: Abdirisak Omar
"""
import csv
import json
import re
import sqlite3
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
TOTAL_CATEGORIES = 6
INACTIVE_DAYS = 180


def load(con):
    for table in ("accounts", "orders"):
        with open(ROOT / "data" / f"{table}.csv") as f:
            rows = list(csv.DictReader(f))
        cols = list(rows[0])
        con.execute(f"CREATE TABLE {table} ({', '.join(cols)})")
        con.executemany(f"INSERT INTO {table} VALUES ({', '.join('?' * len(cols))})",
                        [[r[c] for c in cols] for r in rows])
    con.execute("UPDATE orders SET amount = CAST(amount AS REAL)")
    con.execute("UPDATE accounts SET employees = CAST(employees AS INTEGER)")


def run_queries(con):
    sql = (ROOT / "src" / "queries.sql").read_text()
    out = {}
    for name, body in re.findall(r"-- name: (\w+)\n(.*?)(?=\n-- name:|\Z)", sql, re.S):
        cur = con.execute(body)
        cols = [d[0] for d in cur.description]
        out[name] = [dict(zip(cols, r)) for r in cur.fetchall()]
    return out


def round_half_up(x, digits=1):
    """Round like Excel does (2.25 -> 2.3), not like Python's round() (2.25 -> 2.2)."""
    from decimal import Decimal, ROUND_HALF_UP
    return float(Decimal(repr(x)).quantize(Decimal(1).scaleb(-digits), rounding=ROUND_HALF_UP))


def growth(new, old):
    return None if not old else (new - old) / old


def score_accounts(rows):
    totals = sorted(r["revenue_2025"] + r["revenue_2026"] for r in rows)
    n = len(totals)
    for r in rows:
        total = r["revenue_2025"] + r["revenue_2026"]
        value_pct = sum(t <= total for t in totals) / n          # 0..1, higher = bigger customer
        g = growth(r["revenue_2026"], r["revenue_2025"])
        inactive = r["days_since_order"] is not None and r["days_since_order"] >= INACTIVE_DAYS
        risk = 1.0 if inactive else min(1.0, max(0.0, -(g or 0)))
        whitespace = (TOTAL_CATEGORIES - r["categories_bought"]) / (TOTAL_CATEGORIES - 1)
        r["growth"] = None if g is None else round(g, 4)
        r["priority_score"] = round_half_up(50 * value_pct + 30 * risk + 20 * whitespace, 1)
        if inactive:
            r["action"] = "Win back"
        elif g is not None and g <= -0.20:
            r["action"] = "Save"
        elif r["categories_bought"] <= 2:
            r["action"] = "Cross-sell"
        else:
            r["action"] = "Grow"
    rows.sort(key=lambda r: -r["priority_score"])
    return rows


def summarize(q, accounts):
    t25 = sum(r["revenue_2025"] for r in q["territory_summary"])
    t26 = sum(r["revenue_2026"] for r in q["territory_summary"])
    for group in ("territory_summary", "segment_summary"):
        for r in q[group]:
            r["growth"] = round(growth(r["revenue_2026"], r["revenue_2025"]), 4)
    winback = [a for a in accounts if a["action"] == "Win back"]
    actions = {k: sum(a["action"] == k for a in accounts) for k in ("Win back", "Save", "Cross-sell", "Grow")}
    return {
        "as_of": "2026-12-31", "accounts": len(accounts),
        "revenue_2025": round(t25, 2), "revenue_2026": round(t26, 2), "growth": round(growth(t26, t25), 4),
        "winback_accounts": len(winback),
        "winback_revenue_2025": round(sum(a["revenue_2025"] for a in winback), 2),
        "actions": actions,
        "territories": q["territory_summary"], "segments": q["segment_summary"],
        "categories": q["category_mix"], "monthly": q["monthly_revenue"],
        "call_list": accounts[:25],
    }


def write_csv(path, rows):
    with open(path, "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0]))
        w.writeheader(); w.writerows(rows)


def main():
    con = sqlite3.connect(":memory:")
    load(con)
    q = run_queries(con)
    accounts = score_accounts(q["account_activity"])
    summary = summarize(q, accounts)
    out = ROOT / "output"; out.mkdir(exist_ok=True)
    write_csv(out / "account_scores.csv", accounts)
    write_csv(out / "call_list.csv", accounts[:25])
    (out / "summary.json").write_text(json.dumps(summary, indent=2))
    return summary


if __name__ == "__main__":
    s = main()
    print(f"Revenue 2025 ${s['revenue_2025']:,.0f} -> 2026 ${s['revenue_2026']:,.0f} ({s['growth']:+.1%})")
    for t in s["territories"]:
        print(f"  {t['territory']:<18} {t['growth']:+.1%}  ${t['revenue_2026']:,.0f}")
    print("Actions:", s["actions"])
    print(f"Win-back: {s['winback_accounts']} accounts that spent ${s['winback_revenue_2025']:,.0f} in 2025")
    for a in s["call_list"][:5]:
        print(f"  {a['priority_score']:5.1f} {a['action']:<10} {a['account_name']} ({a['territory']})")
