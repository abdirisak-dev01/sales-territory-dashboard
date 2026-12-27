# Sales Territory Dashboard

**Which sales territories are growing, which customers went quiet, and who should a rep call first?**

▶️ **Live dashboard:** https://abdirisak-dev01.github.io/sales-territory-dashboard/

Built by **Abdirisak Omar** with Python, SQL (SQLite) and Excel. All companies and numbers are **fictional sample data**.

## What it found (sample data)

- Revenue fell **1.8%** to $20.43M in 2026. **Greater Minnesota dropped 23.0%**, while West Metro (+20.0%) and North Metro (+19.7%) grew.
- **41 customers** that spent **$3.27M** in 2025 have not ordered in 180+ days: the fastest revenue to win back.
- **89 accounts** buy 2 or fewer product types: cross-sell opportunities.
- A ranked **call list** of the top 25 accounts, each with a clear next step.

## The problem

A sales rep with hundreds of accounts can't review them all every week. Old customers quietly stop
ordering, good customers buy only one kind of product, and some territories slip without anyone noticing
until the quarter is over. This project turns raw order data into a short list of who to call and why.

## How it works

1. **Data**: `src/generate_data.py` creates 240 fictional business accounts and ~3,900 orders (2025–2026).
2. **SQL**: `src/queries.sql` totals revenue per territory, segment, account, product category and month.
3. **Scoring**: `src/analyze.py` gives every account a **priority score (0–100)** and one action:

| Part | Points | Meaning |
|---|---|---|
| Value | 50 | Where the account's 2-year spend ranks among all accounts |
| Risk | 30 | Full points if no order in 180+ days; otherwise how much spend dropped |
| Whitespace | 20 | Product categories it does not buy yet (out of 6) |

Action: **Win back** (no order in 180+ days) → **Save** (spend down 20%+) → **Cross-sell** (2 or fewer categories) → **Grow**.

4. **Excel**: `output/Sales_Territory_Dashboard.xlsx` repeats the scoring with **live formulas**
   (SUMIFS, COUNTIFS, INDEX/MATCH, RANK). Change a weight on the Settings tab and every score and the call list update.
5. **Dashboard**: `index.html`, one self-contained page with charts, hover details and call-list filters.

## Run it

```bash
pip install -r requirements.txt
python run_all.py          # data -> SQL -> Excel -> dashboard
python -m pytest -q        # 6 tests
```

## Skills shown

SQL (joins, GROUP BY, CASE, date math) · Python · Excel formulas and charts · data cleaning and analysis ·
turning numbers into a sales plan · data visualization

---
© 2026 Abdirisak Omar. Sample data is fictional.
