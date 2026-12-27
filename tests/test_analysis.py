"""Checks that the scoring rules do what the README says. Run: python -m pytest -q"""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "src"))
import analyze


def acct(**kw):
    base = dict(account_id="X", revenue_2025=1000.0, revenue_2026=1000.0, days_since_order=10, categories_bought=4)
    base.update(kw); return base


def test_quiet_180_days_is_win_back():
    rows = analyze.score_accounts([acct(days_since_order=180), acct(account_id="Y")])
    assert {r["account_id"]: r["action"] for r in rows}["X"] == "Win back"


def test_drop_of_20_percent_is_save():
    rows = analyze.score_accounts([acct(revenue_2026=800.0)])
    assert rows[0]["action"] == "Save"


def test_two_categories_is_cross_sell():
    rows = analyze.score_accounts([acct(categories_bought=2)])
    assert rows[0]["action"] == "Cross-sell"


def test_score_stays_between_0_and_100():
    rows = analyze.score_accounts([acct(days_since_order=400, categories_bought=1), acct(account_id="Y", categories_bought=6)])
    assert all(0 <= r["priority_score"] <= 100 for r in rows)


def test_rounding_matches_excel():
    assert analyze.round_half_up(26.25) == 26.3 and analyze.round_half_up(26.24) == 26.2


def test_full_run_totals_add_up():
    s = analyze.main()
    assert abs(sum(t["revenue_2026"] for t in s["territories"]) - s["revenue_2026"]) < 1
    assert sum(s["actions"].values()) == s["accounts"] == 240
    assert len(s["call_list"]) == 25
