"""Build the Excel workbook with LIVE formulas: change a setting and every score updates.
Author: Abdirisak Omar
"""
import csv
from pathlib import Path
from openpyxl import Workbook
from openpyxl.chart import BarChart, Reference
from openpyxl.comments import Comment
from openpyxl.styles import Alignment, Border, Font, PatternFill, Side
from openpyxl.utils import get_column_letter
from openpyxl.worksheet.table import Table, TableStyleInfo
from openpyxl.formatting.rule import CellIsRule

ROOT = Path(__file__).resolve().parent.parent
FONT = "Arial"
HEAD = PatternFill("solid", fgColor="1F3A5F"); HFONT = Font(name=FONT, bold=True, color="FFFFFF")
BLUE = Font(name=FONT, color="0000FF"); BODY = Font(name=FONT); BOLD = Font(name=FONT, bold=True)
YELLOW = PatternFill("solid", fgColor="FFF2CC")
MONEY = '$#,##0;($#,##0);-'; PCT = '0.0%;(0.0%);-'
THIN = Border(bottom=Side(style="thin", color="BFBFBF"))


def header(ws, row, cols):
    for i, c in enumerate(cols, 1):
        cell = ws.cell(row, i, c); cell.font = HFONT; cell.fill = HEAD
        cell.alignment = Alignment(wrap_text=True, vertical="center")


def widths(ws, w):
    for i, x in enumerate(w, 1):
        ws.column_dimensions[get_column_letter(i)].width = x


def main():
    rows = list(csv.DictReader(open(ROOT / "output" / "account_scores.csv")))
    rows.sort(key=lambda r: r["account_id"])
    n = len(rows); last = n + 1
    wb = Workbook()

    # ---------- README ----------
    ws = wb.active; ws.title = "README"
    lines = [("Sales Territory Dashboard", True), ("Built by Abdirisak Omar. All companies and numbers are FICTIONAL sample data.", False), ("", False),
             ("What it answers", True), ("Which territories are growing or shrinking, which past customers went quiet, and who a rep should call first.", False), ("", False),
             ("How to use it", True), ("1. Change the blue numbers on the Settings tab. Every score, summary and the call list update by themselves.", False),
             ("2. Territory Summary and Segment Summary compare 2026 to 2025.", False),
             ("3. Call List shows the 25 accounts with the highest priority score.", False), ("", False),
             ("Priority score (0-100)", True), ("Value: where the account's 2-year spend ranks among all accounts (weight on Settings).", False),
             ("Risk: full points if no order in 180+ days; otherwise how much its spend dropped.", False),
             ("Whitespace: product categories it does not buy yet, out of 6.", False), ("", False),
             ("Colors", True), ("Blue text on yellow = inputs you can change. Black = formulas.", False),
             ("Data period", True), ("Orders from Jan 2025 to Dec 2026. Analysis date: Dec 31, 2026.", False)]
    for i, (t, b) in enumerate(lines, 1):
        ws.cell(i, 1, t).font = Font(name=FONT, bold=b, size=14 if i == 1 else 11)
    ws.column_dimensions["A"].width = 110

    # ---------- Settings ----------
    st = wb.create_sheet("Settings")
    header(st, 1, ["Setting", "Value", "What it means"])
    settings = [("Value weight", 50, "Points for being a big customer"), ("Risk weight", 30, "Points for going quiet or dropping"),
                ("Whitespace weight", 20, "Points for categories not bought yet"), ("Inactive after (days)", 180, "No order for this many days = Win back"),
                ("Save if spend drops by", -0.20, "Change at or below this = Save"), ("Product categories", 6, "How many categories exist")]
    for i, (k, v, d) in enumerate(settings, 2):
        st.cell(i, 1, k).font = BODY
        c = st.cell(i, 2, v); c.font = BLUE; c.fill = YELLOW
        if isinstance(v, float): c.number_format = PCT
        st.cell(i, 3, d).font = BODY
    widths(st, [26, 12, 44])
    S = {k: f"Settings!$B${i}" for i, (k, *_r) in enumerate(settings, 2)}

    # ---------- Accounts ----------
    ac = wb.create_sheet("Accounts")
    cols = ["Account ID", "Account", "Segment", "Territory", "Rep", "Employees", "Revenue 2025 ($)", "Revenue 2026 ($)",
            "Last order", "Days since order", "Categories bought", "Growth", "Total 2 yrs ($)", "Value rank", "Risk",
            "Whitespace", "Priority score", "Action", "Rank"]
    header(ac, 1, cols)
    for i, r in enumerate(rows, 2):
        vals = [r["account_id"], r["account_name"], r["segment"], r["territory"], r["rep_id"], int(r["employees"]),
                float(r["revenue_2025"]), float(r["revenue_2026"]), r["last_order"], int(r["days_since_order"]), int(r["categories_bought"])]
        for j, v in enumerate(vals, 1):
            ac.cell(i, j, v).font = BODY
        f = {
            "L": f'=IF(G{i}=0,"",(H{i}-G{i})/G{i})',
            "M": f"=G{i}+H{i}",
            "N": f"=COUNTIF($M$2:$M${last},\"<=\"&M{i})/COUNT($M$2:$M${last})",
            "O": f'=IF(J{i}>={S["Inactive after (days)"]},1,IF(L{i}="",0,MIN(1,MAX(0,-L{i}))))',
            "P": f'=({S["Product categories"]}-K{i})/({S["Product categories"]}-1)',
            "Q": f'=ROUND({S["Value weight"]}*N{i}+{S["Risk weight"]}*O{i}+{S["Whitespace weight"]}*P{i},1)',
            "R": f'=IF(J{i}>={S["Inactive after (days)"]},"Win back",IF(AND(L{i}<>"",L{i}<={S["Save if spend drops by"]}),"Save",IF(K{i}<=2,"Cross-sell","Grow")))',
            "S": f"=RANK(Q{i},$Q$2:$Q${last})+COUNTIF($Q$2:Q{i},Q{i})-1",
        }
        for col, formula in f.items():
            ac[f"{col}{i}"] = formula; ac[f"{col}{i}"].font = BODY
        for col in "GHM": ac[f"{col}{i}"].number_format = MONEY
        ac[f"L{i}"].number_format = PCT; ac[f"N{i}"].number_format = "0%"
        ac[f"O{i}"].number_format = "0.00"; ac[f"P{i}"].number_format = "0.00"
    ac.freeze_panes = "C2"
    tab = Table(displayName="Accounts", ref=f"A1:S{last}")
    tab.tableStyleInfo = TableStyleInfo(name="TableStyleLight9", showRowStripes=True)
    ac.add_table(tab)
    widths(ac, [10, 28, 15, 17, 6, 10, 14, 14, 11, 9, 10, 9, 14, 8, 7, 9, 9, 11, 6])
    ac["S1"].comment = Comment("1 = call first. Ties are broken by list order.", "Abdirisak Omar")

    A = lambda col: f"Accounts!${col}$2:${col}${last}"

    # ---------- Territory / Segment summaries ----------
    def summary(name, key_col, keys):
        sh = wb.create_sheet(name)
        header(sh, 1, [name.split()[0], "Accounts", "Revenue 2025 ($)", "Revenue 2026 ($)", "Growth", "Win-back accounts", "Win-back 2025 revenue ($)"])
        for i, k in enumerate(keys, 2):
            sh.cell(i, 1, k).font = BODY
            sh[f"B{i}"] = f"=COUNTIF({A(key_col)},A{i})"
            sh[f"C{i}"] = f"=SUMIFS({A('G')},{A(key_col)},A{i})"
            sh[f"D{i}"] = f"=SUMIFS({A('H')},{A(key_col)},A{i})"
            sh[f"E{i}"] = f'=IF(C{i}=0,"",(D{i}-C{i})/C{i})'
            sh[f"F{i}"] = f'=COUNTIFS({A(key_col)},A{i},{A("R")},"Win back")'
            sh[f"G{i}"] = f'=SUMIFS({A("G")},{A(key_col)},A{i},{A("R")},"Win back")'
        t = len(keys) + 2
        sh.cell(t, 1, "Total").font = BOLD
        for col in "BCDFG":
            sh[f"{col}{t}"] = f"=SUM({col}2:{col}{t-1})"; sh[f"{col}{t}"].font = BOLD
        sh[f"E{t}"] = f'=IF(C{t}=0,"",(D{t}-C{t})/C{t})'; sh[f"E{t}"].font = BOLD
        for r in range(2, t + 1):
            for col in "CDG": sh[f"{col}{r}"].number_format = MONEY
            sh[f"E{r}"].number_format = PCT
            for col in "ABCDEFG": sh[f"{col}{r}"].border = THIN
            for col in "BCDEFG":
                if sh[f"{col}{r}"].font != BOLD: sh[f"{col}{r}"].font = BODY
        sh.conditional_formatting.add(f"E2:E{t-1}", CellIsRule(operator="lessThan", formula=["0"], font=Font(name=FONT, color="C00000")))
        sh.conditional_formatting.add(f"E2:E{t-1}", CellIsRule(operator="greaterThan", formula=["0"], font=Font(name=FONT, color="2E7D32")))
        widths(sh, [20, 10, 16, 16, 10, 12, 18])
        ch = BarChart(); ch.type = "bar"; ch.title = "Revenue growth, 2026 vs 2025"; ch.style = 10
        ch.add_data(Reference(sh, min_col=5, min_row=1, max_row=t - 1), titles_from_data=True)
        ch.set_categories(Reference(sh, min_col=1, min_row=2, max_row=t - 1))
        ch.y_axis.number_format = "0%"; ch.legend = None; ch.height = 7.5; ch.width = 16
        ch.roundedCorners = False; ch.title.overlay = False
        ch.x_axis.delete = False; ch.y_axis.delete = False
        ch.x_axis.tickLblPos = "low"  # names at the left edge, not on top of the bars
        ch.x_axis.scaling.orientation = "maxMin"  # same top-to-bottom order as the table
        sh.add_chart(ch, f"A{t + 3}")
        return sh

    territories = ["Greater Minnesota", "West Metro", "South Metro", "North Metro", "East Metro"]
    segments = ["Small Business", "Mid-Market", "Enterprise", "Education", "Government", "Healthcare"]
    summary("Territory Summary", "D", territories)
    summary("Segment Summary", "C", segments)

    # ---------- Call list ----------
    cl = wb.create_sheet("Call List")
    cl["A1"] = "Top 25 accounts to call first (updates when Settings change)"; cl["A1"].font = Font(name=FONT, bold=True, size=13)
    header(cl, 2, ["#", "Account", "Territory", "Segment", "Action", "Priority score", "Revenue 2025 ($)", "Revenue 2026 ($)", "Days since order"])
    pick = {"B": "B", "C": "D", "D": "C", "E": "R", "F": "Q", "G": "G", "H": "H", "I": "J"}
    for k in range(1, 26):
        r = k + 2
        cl[f"A{r}"] = k; cl[f"A{r}"].font = BODY
        for dst, src in pick.items():
            cl[f"{dst}{r}"] = f"=INDEX({A(src)},MATCH($A{r},{A('S')},0))"; cl[f"{dst}{r}"].font = BODY
        cl[f"G{r}"].number_format = MONEY; cl[f"H{r}"].number_format = MONEY
        for col in "ABCDEFGHI": cl[f"{col}{r}"].border = THIN
    widths(cl, [5, 28, 18, 15, 11, 10, 15, 15, 10])
    cl.freeze_panes = "A3"

    wb.move_sheet("Settings", offset=len(wb.sheetnames))
    out = ROOT / "output" / "Sales_Territory_Dashboard.xlsx"
    wb.save(out)
    print("saved", out)


if __name__ == "__main__":
    main()
