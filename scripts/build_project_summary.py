#!/usr/bin/env python3
"""Build a project-summary workbook from a TRC "Employee Labor Detail" export.

Sheet 1 "Project Summary" : one row per project - total hours, revenue billed,
                            effective $/hr, plus a totals row
Sheet 2 "Hours by Week"   : project code columns x weekly-hour rows
Sheet 3 "Revenue by Week" : project code columns x weekly-billing rows
Sheet 4 "Utilization"     : Billable / (40 - PTO - Holiday) per week, with a
                            project-classification table (edit categorize() to
                            change what counts as billable / PTO / holiday)

Weeks are bucketed by the Monday of the week each detail row's date falls in.

Usage:
    python scripts/build_project_summary.py <labor_detail.xlsx> <output.xlsx>

Requires: openpyxl  (pip install openpyxl)
"""
import sys, datetime
from collections import defaultdict
import openpyxl
from openpyxl.styles import Font, Alignment, PatternFill, Border, Side
from openpyxl.utils import get_column_letter


def parse(path):
    wb = openpyxl.load_workbook(path, read_only=True, data_only=True)
    ws = wb["Employee Labor Detail"]
    cur = None
    projects = {}          # code -> name
    detail = []            # (code, date, hours, billing)
    for r in ws.iter_rows(values_only=True):
        r = list(r) + [None] * (15 - len(r))
        c0 = r[0]
        if isinstance(c0, str) and c0.startswith("Project:"):
            m = c0[len("Project:"):].strip()
            code = m.split()[0]
            projects[code] = m[len(code):].strip()
            cur = code
            continue
        date, hours, billing = r[5], r[10], r[13]
        if isinstance(date, datetime.datetime) and cur:
            detail.append((cur, date, hours or 0, billing or 0))
    return projects, detail


def week_monday(d):
    return (d - datetime.timedelta(days=d.weekday())).date()


def categorize(code, name, billing_by_code):
    """Classify a project code for the utilization calc."""
    if code == "000OHVACA.0000.0000":
        return "PTO"
    if code == "000OHHOLI.0000.0000":
        return "Holiday"
    if code == "000OHUNCP.0000.0000":
        return "Uncomp"
    if code == "000OHGENL.0000.0000":
        return "Overhead"
    # any code that ever produced billing is treated as billable
    if abs(billing_by_code.get(code, 0.0)) > 0:
        return "Billable"
    return "Non-billable"


def build(in_path, out_path):
    projects, detail = parse(in_path)

    # aggregate
    hours = defaultdict(float)    # (week, code)
    rev = defaultdict(float)
    for code, date, h, b in detail:
        wk = week_monday(date)
        hours[(wk, code)] += h
        rev[(wk, code)] += b

    codes = sorted(projects)                       # stable column order
    weeks = sorted({week_monday(d) for _, d, _, _ in detail})
    # fill in any gap weeks so the time series is continuous
    if weeks:
        wk = weeks[0]
        full = []
        while wk <= weeks[-1]:
            full.append(wk)
            wk += datetime.timedelta(days=7)
        weeks = full

    wb = openpyxl.Workbook()
    thin = Side(style="thin", color="D0D0D0")
    border = Border(bottom=thin, right=thin)
    name_font = Font(size=8, italic=True, color="555555")
    code_font = Font(bold=True, size=9)
    hdr_fill = PatternFill("solid", fgColor="1F4E78")
    hdr_font = Font(bold=True, color="FFFFFF")
    tot_fill = PatternFill("solid", fgColor="F2F2F2")
    tot_font = Font(bold=True)

    def make_sheet(ws, data, numfmt, title):
        # Row 1: title. Row 2: project names. Row 3: codes header.
        ws.cell(1, 1, title).font = Font(bold=True, size=12)
        ws.cell(2, 1, "Project name >").font = name_font
        hcell = ws.cell(3, 1, "Week starting")
        hcell.font = hdr_font
        hcell.fill = hdr_fill
        hcell.alignment = Alignment(horizontal="left")
        for j, code in enumerate(codes):
            col = 2 + j
            nc = ws.cell(2, col, projects[code])
            nc.font = name_font
            nc.alignment = Alignment(horizontal="right", wrap_text=False)
            cc = ws.cell(3, col, code)
            cc.font = hdr_font
            cc.fill = hdr_fill
            cc.alignment = Alignment(horizontal="right")
        tcol = 2 + len(codes)
        tc = ws.cell(3, tcol, "Weekly Total")
        tc.font = hdr_font
        tc.fill = hdr_fill
        tc.alignment = Alignment(horizontal="right")

        # data rows
        row = 4
        for wk in weeks:
            ws.cell(row, 1, wk.strftime("%Y-%m-%d")).font = Font(size=9)
            rowtot = 0.0
            for j, code in enumerate(codes):
                v = data.get((wk, code), 0.0)
                if v:
                    c = ws.cell(row, 2 + j, round(v, 2))
                    c.number_format = numfmt
                rowtot += v
            c = ws.cell(row, tcol, round(rowtot, 2))
            c.number_format = numfmt
            c.font = tot_font
            c.fill = tot_fill
            row += 1

        # totals row (column sums)
        ws.cell(row, 1, "Project Total").font = tot_font
        ws.cell(row, 1).fill = tot_fill
        grand = 0.0
        for j, code in enumerate(codes):
            s = sum(data.get((wk, code), 0.0) for wk in weeks)
            grand += s
            c = ws.cell(row, 2 + j, round(s, 2))
            c.number_format = numfmt
            c.font = tot_font
            c.fill = tot_fill
        c = ws.cell(row, tcol, round(grand, 2))
        c.number_format = numfmt
        c.font = tot_font
        c.fill = tot_fill

        # widths + freeze
        ws.column_dimensions["A"].width = 14
        for j in range(len(codes)):
            ws.column_dimensions[get_column_letter(2 + j)].width = 13
        ws.column_dimensions[get_column_letter(tcol)].width = 14
        ws.freeze_panes = "B4"

    ws1 = wb.active
    ws1.title = "Hours by Week"
    make_sheet(ws1, hours, "0.00", "Weekly Hours by Project Code")

    ws2 = wb.create_sheet("Revenue by Week")
    make_sheet(ws2, rev, '#,##0.00', "Weekly Revenue Billed by Project Code")

    # ---- Sheet 3: Utilization ----
    billing_by_code = defaultdict(float)
    for code, _, _, b in detail:
        billing_by_code[code] += b
    cat_of = {c: categorize(c, projects[c], billing_by_code) for c in projects}

    CATS = ["Billable", "Non-billable", "Overhead", "PTO", "Holiday", "Uncomp"]
    # weekly hours per category
    wk_cat = defaultdict(float)   # (week, cat) -> hours
    for code, date, h, b in detail:
        wk_cat[(week_monday(date), cat_of[code])] += h

    ws3 = wb.create_sheet("Utilization")
    ws3.cell(1, 1, "Utilization").font = Font(bold=True, size=12)
    ws3.cell(2, 1, "Utilization = Billable hours / (40 − PTO − Holiday)").font = \
        Font(italic=True, color="555555")
    ws3.cell(3, 1, "Basis is a standard 40-hour week; PTO and Holiday reduce the available base.").font = \
        Font(italic=True, size=8, color="777777")

    STD_WEEK = 40.0
    headers = ["Week starting", "Billable", "Non-billable", "Overhead",
               "PTO", "Holiday", "Uncomp", "Std basis",
               "Available (40−PTO−Hol)", "Utilization %"]
    hr = 5
    for j, htxt in enumerate(headers):
        c = ws3.cell(hr, 1 + j, htxt)
        c.font = hdr_font
        c.fill = hdr_fill
        c.alignment = Alignment(horizontal="right" if j else "left", wrap_text=True)

    row = hr + 1
    tot = defaultdict(float)
    for wk in weeks:
        vals = {cat: wk_cat.get((wk, cat), 0.0) for cat in CATS}
        avail = STD_WEEK - vals["PTO"] - vals["Holiday"]
        util = (vals["Billable"] / avail) if avail else None
        for cat in CATS:
            tot[cat] += vals[cat]
        ws3.cell(row, 1, wk.strftime("%Y-%m-%d")).font = Font(size=9)
        cells = [vals["Billable"], vals["Non-billable"], vals["Overhead"],
                 vals["PTO"], vals["Holiday"], vals["Uncomp"], STD_WEEK, avail]
        for j, v in enumerate(cells):
            c = ws3.cell(row, 2 + j, round(v, 2))
            c.number_format = "0.00"
        uc = ws3.cell(row, 10, util)
        uc.number_format = "0.0%"
        row += 1

    # totals row
    std_t = STD_WEEK * len(weeks)
    avail_t = std_t - tot["PTO"] - tot["Holiday"]
    util_t = tot["Billable"] / avail_t if avail_t else None
    ws3.cell(row, 1, "TOTAL").font = tot_font
    ws3.cell(row, 1).fill = tot_fill
    trow = [tot["Billable"], tot["Non-billable"], tot["Overhead"],
            tot["PTO"], tot["Holiday"], tot["Uncomp"], std_t, avail_t]
    for j, v in enumerate(trow):
        c = ws3.cell(row, 2 + j, round(v, 2))
        c.number_format = "0.00"
        c.font = tot_font
        c.fill = tot_fill
    c = ws3.cell(row, 10, util_t)
    c.number_format = "0.0%"
    c.font = tot_font
    c.fill = tot_fill

    # widths
    ws3.column_dimensions["A"].width = 14
    for j in range(1, len(headers)):
        ws3.column_dimensions[get_column_letter(1 + j)].width = 13
    ws3.column_dimensions[get_column_letter(len(headers))].width = 13
    ws3.freeze_panes = "B6"

    # classification legend below the table
    lr = row + 3
    ws3.cell(lr, 1, "Project classification (edit categorize() to change)").font = tot_font
    for j, h in enumerate(["Code", "Category", "Hours", "Billing", "Name"]):
        c = ws3.cell(lr + 1, 1 + j, h)
        c.font = hdr_font
        c.fill = hdr_fill
    ph = defaultdict(float)
    for code, _, h, _ in detail:
        ph[code] += h
    rr = lr + 2
    for code in sorted(projects, key=lambda c: (cat_of[c], -ph[c])):
        ws3.cell(rr, 1, code).font = Font(size=9)
        ws3.cell(rr, 2, cat_of[code]).font = Font(size=9)
        ws3.cell(rr, 3, round(ph[code], 2)).number_format = "0.00"
        ws3.cell(rr, 4, round(billing_by_code[code], 2)).number_format = "#,##0.00"
        ws3.cell(rr, 5, projects[code]).font = Font(size=9)
        rr += 1
    ws3.column_dimensions["E"].width = 42

    # ---- Sheet 4: Project Summary (one row per project) ----
    ph_all = defaultdict(float)
    pb_all = defaultdict(float)
    for code, _, h, b in detail:
        ph_all[code] += h
        pb_all[code] += b
    ws4 = wb.create_sheet("Project Summary")
    ws4.cell(1, 1, "Project Summary").font = Font(bold=True, size=12)
    p_headers = ["Project code", "Project name", "Total Hours",
                 "Revenue Billed", "Eff. $/hr"]
    for j, htxt in enumerate(p_headers):
        c = ws4.cell(3, 1 + j, htxt)
        c.font = hdr_font
        c.fill = hdr_fill
        c.alignment = Alignment(horizontal="right" if j >= 2 else "left")
    # active projects only (any hours or billing), by revenue then hours desc
    active = [c for c in projects if ph_all[c] or pb_all[c]]
    active.sort(key=lambda c: (-pb_all[c], -ph_all[c]))
    r = 4
    for code in active:
        ws4.cell(r, 1, code).font = Font(size=9)
        ws4.cell(r, 2, projects[code]).font = Font(size=9)
        ws4.cell(r, 3, round(ph_all[code], 2)).number_format = "0.00"
        ws4.cell(r, 4, round(pb_all[code], 2)).number_format = "#,##0.00"
        rate = (pb_all[code] / ph_all[code]) if ph_all[code] else None
        rc = ws4.cell(r, 5, round(rate, 2) if rate is not None else None)
        rc.number_format = "#,##0.00"
        r += 1
    # totals
    th = sum(ph_all[c] for c in active)
    tb = sum(pb_all[c] for c in active)
    ws4.cell(r, 1, "TOTAL").font = tot_font
    ws4.cell(r, 1).fill = tot_fill
    ws4.cell(r, 2).fill = tot_fill
    for col, val, fmt in ((3, round(th, 2), "0.00"),
                          (4, round(tb, 2), "#,##0.00"),
                          (5, round(tb / th, 2) if th else None, "#,##0.00")):
        c = ws4.cell(r, col, val)
        c.number_format = fmt
        c.font = tot_font
        c.fill = tot_fill
    ws4.column_dimensions["A"].width = 22
    ws4.column_dimensions["B"].width = 42
    for col in ("C", "D", "E"):
        ws4.column_dimensions[col].width = 14
    ws4.freeze_panes = "A4"

    # order sheets: Project Summary first, then weekly detail, then utilization
    wb.move_sheet("Project Summary", -(wb.index(ws4)))

    wb.save(out_path)
    print(f"utilization (40-hr basis): {util_t:.1%} = "
          f"{tot['Billable']:.2f} billable / {avail_t:.2f} available")
    print(f"project summary: {len(active)} active projects, "
          f"{th:.2f} hrs, ${tb:,.2f} billed, blended ${tb/th:,.2f}/hr")
    print("wrote", out_path)
    print("weeks:", len(weeks), "projects:", len(codes))
    print("total hours:", round(sum(hours.values()), 2))
    print("total billing:", round(sum(rev.values()), 2))


if __name__ == "__main__":
    build(sys.argv[1], sys.argv[2])
