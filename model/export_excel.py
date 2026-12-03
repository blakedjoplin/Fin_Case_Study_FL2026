"""Build the Excel version of the model: docs/fin-case-model.xlsx

Every number is a live formula driven by the blue input cells on the Inputs sheet,
so changing one input updates the whole workbook. Inputs are pulled from
breakeven.py, so the workbook and the website always start from the same values.

Run:  python model/export_excel.py      (then recalc with LibreOffice or open in Excel)
"""
from pathlib import Path
import sys

from openpyxl import Workbook
from openpyxl.comments import Comment
from openpyxl.styles import Alignment, Border, Font, PatternFill, Side
from openpyxl.workbook.defined_name import DefinedName

sys.path.insert(0, str(Path(__file__).parent))
import breakeven as m  # noqa: E402

OUT = Path(__file__).resolve().parent.parent / "docs" / "fin-case-model.xlsx"

F = "Arial"
BLUE = Font(name=F, color="0000FF")
BLACK = Font(name=F)
GREEN = Font(name=F, color="008000")
BOLD = Font(name=F, bold=True)
TITLE = Font(name=F, bold=True, size=14)
NOTE = Font(name=F, italic=True, color="666666", size=9)
HDR_FILL = PatternFill("solid", fgColor="DCE6F1")
KEY_FILL = PatternFill("solid", fgColor="FFFF00")
THIN = Border(bottom=Side(style="thin", color="999999"))
B1 = '#,##0.0;(#,##0.0);"-"'          # $ billions, one decimal
B2 = '#,##0.00;(#,##0.00);"-"'
PCT = '0.0%;(0.0%);"-"'
YR = "0"

wb = Workbook()


def name(ws, cell, nm):
    ref = f"'{ws.title}'!${cell[0]}${cell[1:]}" if cell[1].isdigit() else f"'{ws.title}'!{cell}"
    col = "".join(c for c in cell if c.isalpha())
    row = "".join(c for c in cell if c.isdigit())
    wb.defined_names[nm] = DefinedName(nm, attr_text=f"'{ws.title}'!${col}${row}")


def hdr(ws, row, labels, col=1):
    for i, t in enumerate(labels):
        c = ws.cell(row=row, column=col + i, value=t)
        c.font, c.fill, c.border = BOLD, HDR_FILL, THIN
        c.alignment = Alignment(wrap_text=True, vertical="center")


def put(ws, ref, value, font=BLACK, fmt=None, comment=None):
    c = ws[ref]
    c.value, c.font = value, font
    if fmt:
        c.number_format = fmt
    if comment:
        c.comment = Comment(comment, "Fin Case model")
    return c


# ---------------------------------------------------------------- How to use
ws = wb.active
ws.title = "How to use"
lines = [
    ("What would AI data centers have to earn? — Excel model", TITLE),
    ("FIN 3010, Saint Louis University · Blake Joplin & Gianni Herdlick · data as of Q3 2026 earnings (Oct 2026)", NOTE),
    ("", BLACK),
    ("How to use", BOLD),
    ("1. Change any BLUE number on the Inputs sheet. Everything else is a formula and updates automatically.", BLACK),
    ("2. Yellow cells are the key assumptions (required return, lives, server share, margin, growth after 2026).", BLACK),
    ("3. Black = formula. Green = pulled from another sheet. Don't type over black or green cells.", BLACK),
    ("", BLACK),
    ("Sheets", BOLD),
    ("Inputs — company capex guidance, 2025 actual capex, cloud revenue, AWS margin, 2024 base, and the assumption levers.", BLACK),
    ("One year — break-even cash flow for 2026 capex (Excel PMT), revenue needed, and scenarios.", BLACK),
    ("Multi-year — stacks each year's spending (2025 actual, 2026 guidance, later years assumed) and shows revenue needed each year 2026–2040.", BLACK),
    ("Worth it test — lowest yearly growth in AWS + Google Cloud + Azure revenue that covers the build-out, vs. actual growth.", BLACK),
    ("Sources — where every input came from.", BLACK),
    ("", BLACK),
    ("The finance", BOLD),
    ("Break-even cash flow C = I × r / (1 − (1 + r)^−n), the same as Excel =PMT(r, n, −I). NPV = 0 at that cash flow.", BLACK),
    ("Revenue needed = (C − tax × depreciation) ÷ (EBITDA margin × (1 − tax)), with straight-line depreciation.", BLACK),
    ("Each year's capex starts earning the year after it's spent; servers and buildings are separate annuities.", BLACK),
    ("", BLACK),
    ("Back-of-the-envelope model done as a class project (FIN 3010, SLU). Not a forecast or investment advice.", NOTE),
]
for i, (t, f) in enumerate(lines, start=1):
    ws.cell(row=i, column=1, value=t).font = f
ws.column_dimensions["A"].width = 120

# ---------------------------------------------------------------- Inputs
ws = wb.create_sheet("Inputs")
ws["A1"].value, ws["A1"].font = "Inputs (blue = edit me)", TITLE
ws.column_dimensions["A"].width = 38
for col, w in zip("BCDEFG", (12, 12, 14, 14, 30, 60)):
    ws.column_dimensions[col].width = w

hdr(ws, 3, ["2026 capex guidance ($B)", "Low", "High", "Used (midpoint)", "Include (1/0)", "Basis", "Source"])
cap = [
    ("Amazon", 220, 220, 1, "cash capex", "Q3 2026 release, 8-K Ex. 99.1"),
    ("Alphabet", 195, 205, 1, "capex", "Q3 2026 earnings call (CFO)"),
    ("Microsoft", 170, 170, 1, "calendar 2026, incl. finance leases", "FY27 Q1 earnings call (CFO)"),
    ("Meta", 135, 145, 0, "incl. finance lease principal", "Q3 2026 release — excluded by default: no cloud business"),
]
for i, (co, lo, hi, inc, basis, src) in enumerate(cap, start=4):
    put(ws, f"A{i}", co)
    put(ws, f"B{i}", lo, BLUE, B1)
    put(ws, f"C{i}", hi, BLUE, B1)
    put(ws, f"D{i}", f"=AVERAGE(B{i}:C{i})", BLACK, B1)
    put(ws, f"E{i}", inc, BLUE, "0")
    put(ws, f"F{i}", basis)
    put(ws, f"G{i}", src, NOTE)
put(ws, "A8", "2026 capex in the test ($B)", BOLD)
put(ws, "D8", "=SUMPRODUCT(D4:D7,E4:E7)", BOLD, B1)
name(ws, "D8", "capex_2026")

hdr(ws, 10, ["2025 actual capex ($B)", "Amount", "", "", "", "Basis", "Source"])
c25 = [
    ("Amazon", m.CAPEX_2025_B["Amazon"], "purchases of property and equipment", "Q4 2025 release, cash flow statement"),
    ("Alphabet", m.CAPEX_2025_B["Alphabet"], "capital expenditures", "FY2025 10-K, MD&A"),
    ("Microsoft", m.CAPEX_2025_B["Microsoft"], "calendar 2025 incl. finance leases: 21.4 + 24.2 + 34.9 + 37.5",
     "CFO on quarterly calls, as reported in news coverage"),
]
for i, (co, v, basis, src) in enumerate(c25, start=11):
    put(ws, f"A{i}", co)
    put(ws, f"B{i}", v, BLUE, B1)
    put(ws, f"F{i}", basis)
    put(ws, f"G{i}", src, NOTE)
put(ws, "A14", "Include 2025 spending (1/0)")
put(ws, "B14", 1, BLUE, "0")
put(ws, "A15", "2025 capex in the test ($B)", BOLD)
put(ws, "B15", "=SUM(B11:B13)*B14", BOLD, B1)
name(ws, "B15", "capex_2025")

hdr(ws, 17, ["Cloud revenue ($B per quarter)", "Q3 2026", "Q3 2025", "", "", "", "Source"])
rev = [
    ("AWS", m.CLOUD_REV_Q3_B["AWS"], m.CLOUD_REV_Q3_2025_B["AWS"], "Amazon Q3 2026 release / 10-Q"),
    ("Google Cloud", m.CLOUD_REV_Q3_B["Google Cloud"], m.CLOUD_REV_Q3_2025_B["Google Cloud"], "Alphabet Q3 2026 call"),
    ("Azure", m.CLOUD_REV_Q3_B["Azure"], m.CLOUD_REV_Q3_2025_B["Azure"], "Microsoft FY27 Q1 release (first quarterly Azure $ figure)"),
]
for i, (seg, now, ago, src) in enumerate(rev, start=18):
    put(ws, f"A{i}", seg)
    put(ws, f"B{i}", now, BLUE, B2)
    put(ws, f"C{i}", ago, BLUE, B2)
    put(ws, f"G{i}", src, NOTE)
put(ws, "A21", "Run rate today (Q3 2026 × 4, $B)", BOLD)
put(ws, "B21", "=SUM(B18:B20)*4", BOLD, B1)
name(ws, "B21", "run_rate")
put(ws, "A22", "Growth over the past year", BOLD)
put(ws, "B22", "=SUM(B18:B20)/SUM(C18:C20)-1", BOLD, PCT)
name(ws, "B22", "cur_growth")

hdr(ws, 24, ["AWS EBITDA margin (Q3 2026, $B)", "Amount", "", "", "", "", "Source"])
put(ws, "A25", "AWS operating income")
put(ws, "B25", 17.773, BLUE, B2)
put(ws, "A26", "AWS depreciation & amortization")
put(ws, "B26", 9.230, BLUE, B2)
put(ws, "G25", "Amazon Q3 2026 release / 10-Q segment note", NOTE)
put(ws, "A27", "AWS sales")
put(ws, "B27", "=B18", BLACK, B2)
put(ws, "A28", "AWS EBITDA margin (our calculation)", BOLD)
put(ws, "B28", "=(B25+B26)/B27", BOLD, PCT)

hdr(ws, 30, ["2024 revenue already earned ($B)", "Amount", "", "", "", "", "Source"])
base = [("AWS", m.BASE_2024_B["AWS"], "Amazon Q4 2024 release"),
        ("Google Cloud", m.BASE_2024_B["Google Cloud"], "Alphabet 2024, as reported"),
        ("Azure", m.BASE_2024_B["Azure"], "Microsoft FY25 (Jul 2024–Jun 2025) 'surpassed $75 billion' — approximation")]
for i, (seg, v, src) in enumerate(base, start=31):
    put(ws, f"A{i}", seg)
    put(ws, f"B{i}", v, BLUE, B1)
    put(ws, f"G{i}", src, NOTE)
put(ws, "A34", "2024 base ($B)", BOLD)
put(ws, "B34", "=SUM(B31:B33)", BOLD, B1)
name(ws, "B34", "base_2024")

hdr(ws, 36, ["Assumptions (levers)", "Value", "", "", "", "Why", ""])
levers = [
    (37, "Required return (WACC)", m.REQUIRED_RETURN, PCT, "r_req", "Assumption; try 8%–12%"),
    (38, "Server and chip life (years)", m.SERVER_LIFE, "0.0", "srv_life", "Alphabet 6; Meta 5.5; Microsoft 2–6; Amazon 5–6 (10-Ks)"),
    (39, "Share of capex in servers and chips", m.SERVER_SHARE, PCT, "srv_share", "Alphabet CFO: ~65% servers/networking, 35% data centers"),
    (40, "Building and power life (years)", m.BUILDING_LIFE, "0", "bld_life", "Assumption within Alphabet's 7–40 yr range"),
    (41, "Tax rate", m.TAX, PCT, "tax", "US federal statutory"),
    (43, "Capex growth per year after 2026", m.GROWTH_AFTER_2026, PCT, "growth", "Assumption: no 2027+ guidance yet"),
    (44, "Last year of spending", m.LAST_VINTAGE, YR, "last_vintage", "2025–2029 = five years; max 2030"),
]
for row, label, v, fmt, nm, why in levers:
    put(ws, f"A{row}", label)
    c = put(ws, f"B{row}", v, BLUE, fmt)
    c.fill = KEY_FILL
    put(ws, f"F{row}", why, NOTE)
    name(ws, f"B{row}", nm)
put(ws, "A42", "EBITDA margin on new revenue")
c = put(ws, "B42", "=B28", BLACK, PCT,
        "Defaults to AWS's actual margin (B28). Type a number (e.g. 0.40) to override.")
c.fill = KEY_FILL
put(ws, "F42", "Defaults to AWS's Q3 2026 EBITDA margin; type over to test", NOTE)
name(ws, "B42", "margin")

# ---------------------------------------------------------------- One year
ws = wb.create_sheet("One year")
ws["A1"].value, ws["A1"].font = "2026 capex as one project: break-even cash flow and revenue needed", TITLE
ws.column_dimensions["A"].width = 44
for col in "BCDEFGHIJK":
    ws.column_dimensions[col].width = 14
put(ws, "A3", "2026 capex in the test ($B)", BOLD)
put(ws, "B3", "=capex_2026", GREEN, B1)

put(ws, "A5", "A. Break-even after-tax cash flow per year, single life ($B) — =PMT(rate, life, −capex)", BOLD)
hdr(ws, 6, ["Required return ↓ / Life (years) →", 3, 4, 5, 6, 25])
for j in range(5):
    ws.cell(row=6, column=2 + j).number_format = YR
for i, rate in enumerate((0.08, 0.10, 0.12), start=7):
    put(ws, f"A{i}", rate, BLUE, PCT)
    for j, col in enumerate("BCDEF"):
        put(ws, f"{col}{i}", f"=PMT($A{i},{col}$6,-$B$3)", BLACK, B1)

put(ws, "A11", "B. Base case (uses the Inputs sheet)", BOLD)
rows = [
    ("Servers and chips ($B)", "=B3*srv_share", B1),
    ("Buildings and power ($B)", "=B3*(1-srv_share)", B1),
    ("Cash flow needed: servers ($B/yr)", "=PMT(r_req,srv_life,-B12)", B1),
    ("Cash flow needed: buildings ($B/yr)", "=PMT(r_req,bld_life,-B13)", B1),
    ("Total cash flow needed, years 1–server life ($B/yr)", "=B14+B15", B1),
    ("Straight-line depreciation ($B/yr)", "=B12/srv_life+B13/bld_life", B1),
    ("New revenue needed per year ($B)", "=(B16-tax*B17)/(margin*(1-tax))", B1),
    ("…as a share of AWS + Google Cloud + Azure today", "=B18/run_rate", PCT),
    ("NPV check: all capex as 6-year assets at r (should be 0)", "=-B3+PV(r_req,6,-PMT(r_req,6,-B3))", B2),
]
for i, (label, f, fmt) in enumerate(rows, start=12):
    put(ws, f"A{i}", label, BOLD if "New revenue" in label else BLACK)
    put(ws, f"B{i}", f, BOLD if "New revenue" in label else BLACK, fmt)

put(ws, "A23", "C. Scenarios (blue cells are this row's own assumptions; base row follows Inputs)", BOLD)
hdr(ws, 24, ["Scenario", "Return", "Server life", "Server share", "Bldg life", "Margin",
             "Cash flow ($B/yr)", "Depreciation ($B/yr)", "Revenue needed ($B/yr)", "% of today"])
scen = [
    ("Base case", "=r_req", "=srv_life", "=srv_share", "=bld_life", "=margin"),
    ("Everything lasts 6 years", "=r_req", 6, 1, "=bld_life", "=margin"),
    ("Lower margin (40%), everything 6 years", "=r_req", 6, 1, "=bld_life", 0.40),
    ("Chips obsolete in 3 years", "=r_req", 3, "=srv_share", "=bld_life", "=margin"),
]
for i, (label, *vals) in enumerate(scen, start=25):
    put(ws, f"A{i}", label)
    for col, v, fmt in zip("BCDEF", vals, (PCT, "0.0", PCT, "0", PCT)):
        put(ws, f"{col}{i}", v, GREEN if isinstance(v, str) else BLUE, fmt)
    put(ws, f"G{i}", f"=PMT(B{i},C{i},-$B$3*D{i})+PMT(B{i},E{i},-$B$3*(1-D{i}))", BLACK, B1)
    put(ws, f"H{i}", f"=$B$3*D{i}/C{i}+$B$3*(1-D{i})/E{i}", BLACK, B1)
    put(ws, f"I{i}", f"=(G{i}-tax*H{i})/(F{i}*(1-tax))", BOLD, B1)
    put(ws, f"J{i}", f"=I{i}/run_rate", BLACK, PCT)

# ---------------------------------------------------------------- Multi-year
ws = wb.create_sheet("Multi-year")
ws["A1"].value, ws["A1"].font = "Several years of spending: revenue each year's capex must produce ($B)", TITLE
put(ws, "A2", "Each vintage starts earning the year after it's spent. Servers pay back over the server life, "
              "buildings over the building life.", NOTE)
ws.column_dimensions["A"].width = 30
VCOLS = "BCDEFG"                         # vintages 2025..2030
VINT = list(range(2025, 2031))
YEARS = list(range(2026, 2041))
for col in VCOLS + "HIJ":
    ws.column_dimensions[col].width = 13

hdr(ws, 4, ["Vintage (year spent)"] + VINT + ["Total"])
for col in VCOLS:
    ws[f"{col}4"].number_format = YR
put(ws, "A5", "Capex ($B)", BOLD)
put(ws, "B5", "=capex_2025", GREEN, B1)
put(ws, "C5", "=capex_2026", GREEN, B1)
for col, v in zip(VCOLS[2:], VINT[2:]):
    put(ws, f"{col}5", f"=IF({col}$4<=last_vintage,capex_2026*(1+growth)^({col}$4-2026),0)", BLACK, B1)
put(ws, "H5", "=SUM(B5:G5)", BOLD, B1)
put(ws, "A6", "Source", NOTE)
for col, t in zip(VCOLS, ["actual", "guidance", "assumed", "assumed", "assumed", "assumed"]):
    put(ws, f"{col}6", t, NOTE)


def grid(top, title, cell_formula, total=True, fmt=B1):
    put(ws, f"A{top}", title, BOLD)
    hdr(ws, top + 1, ["Calendar year"] + VINT + (["Total", "% of today"] if total else []))
    for col in VCOLS:
        ws[f"{col}{top + 1}"].number_format = YR
    for r, y in enumerate(YEARS, start=top + 2):
        put(ws, f"A{r}", y, BLACK, YR)
        for col in VCOLS:
            put(ws, f"{col}{r}", cell_formula(col, r), BLACK, fmt)
        if total:
            put(ws, f"H{r}", f"=SUM(B{r}:G{r})", BOLD, B1)
            put(ws, f"I{r}", f"=H{r}/run_rate", BLACK, PCT)
    return top + 2, top + 1 + len(YEARS)


def k(col, r):          # years since the vintage was spent
    return f"($A{r}-{col}$4)"


cf0, cf1 = grid(8, "1. After-tax cash flow needed ($B/yr)", lambda c, r: (
    f"=IF(AND({k(c, r)}>=1,{k(c, r)}<=srv_life),PMT(r_req,srv_life,-{c}$5*srv_share),0)"
    f"+IF(AND({k(c, r)}>=1,{k(c, r)}<=bld_life),PMT(r_req,bld_life,-{c}$5*(1-srv_share)),0)"), total=False)
dp0, dp1 = grid(cf1 + 3, "2. Straight-line depreciation ($B/yr)", lambda c, r: (
    f"=IF(AND({k(c, r)}>=1,{k(c, r)}<=srv_life),{c}$5*srv_share/srv_life,0)"
    f"+IF(AND({k(c, r)}>=1,{k(c, r)}<=bld_life),{c}$5*(1-srv_share)/bld_life,0)"), total=False)
off_cf, off_dp = cf0, dp0
rv0, rv1 = grid(dp1 + 3, "3. New revenue needed ($B/yr) = (cash flow − tax × depreciation) ÷ (margin × (1 − tax))",
                lambda c, r: (f"=IF({c}{r - (rv_top := 0) - (dp1 + 5 - cf0) + 0}>0,0,0)"))  # placeholder, rewritten below
# rewrite revenue grid with correct row offsets
for idx, y in enumerate(YEARS):
    r = rv0 + idx
    rc, rd = cf0 + idx, dp0 + idx
    for col in VCOLS:
        ws[f"{col}{r}"].value = (f"=IF({col}{rc}>0,MAX(0,({col}{rc}-tax*{col}{rd})/(margin*(1-tax))),0)")

s0 = rv1 + 2
put(ws, f"A{s0}", "Peak revenue needed ($B/yr)", BOLD)
put(ws, f"B{s0}", f"=MAX(H{rv0}:H{rv1})", BOLD, B1)
put(ws, f"A{s0 + 1}", "First peak year", BOLD)
put(ws, f"B{s0 + 1}", f"=INDEX(A{rv0}:A{rv1},MATCH(B{s0},H{rv0}:H{rv1},0))", BOLD, YR)
put(ws, f"A{s0 + 2}", "Peak as % of today's three clouds", BOLD)
put(ws, f"B{s0 + 2}", f"=B{s0}/run_rate", BOLD, PCT)
put(ws, f"A{s0 + 3}", "Total capex in this view ($B)", BOLD)
put(ws, f"B{s0 + 3}", "=H5", BOLD, B1)
MY_REV = (rv0, rv1)

# ---------------------------------------------------------------- Worth it test
ws = wb.create_sheet("Worth it test")
ws["A1"].value, ws["A1"].font = "Is it worth it? Growth AWS + Google Cloud + Azure need to cover the build-out", TITLE
put(ws, "A2", "Required revenue each year = 2024 base (older data centers) + new revenue the build-out needs. "
              "Growth needed = the constant yearly growth from today's run rate that reaches it.", NOTE)
ws.column_dimensions["A"].width = 44
for col in "BCDE":
    ws.column_dimensions[col].width = 18
hdr(ws, 4, ["Calendar year", "New revenue needed ($B)", "Required total ($B)", "Growth needed per year", "Covered at current growth?"])
first = 5
for i, y in enumerate(YEARS[1:]):          # 2027..2040
    r = first + i
    src = MY_REV[0] + 1 + i                # Multi-year revenue row for year y
    put(ws, f"A{r}", y, BLACK, YR)
    put(ws, f"B{r}", f"='Multi-year'!H{src}", GREEN, B1)
    put(ws, f"C{r}", f"=base_2024+B{r}", BLACK, B1)
    put(ws, f"D{r}", f"=(C{r}/run_rate)^(1/(A{r}-2026))-1", BLACK, PCT)
    put(ws, f"E{r}", f'=IF(run_rate*(1+cur_growth)^(A{r}-2026)>=C{r},"yes","no")', BLACK)
last = first + len(YEARS) - 2
t = last + 2
put(ws, f"A{t}", "Growth needed per year (the bar)", BOLD)
c = put(ws, f"B{t}", f"=MAX(D{first}:D{last})", BOLD, PCT)
c.fill = KEY_FILL
put(ws, f"A{t + 1}", "Tightest year", BOLD)
put(ws, f"B{t + 1}", f"=INDEX(A{first}:A{last},MATCH(B{t},D{first}:D{last},0))", BOLD, YR)
put(ws, f"A{t + 2}", "Actual growth, past year", BOLD)
put(ws, f"B{t + 2}", "=cur_growth", GREEN, PCT)
put(ws, f"A{t + 3}", "Verdict", BOLD)
put(ws, f"B{t + 3}", f'=IF(B{t + 2}>=B{t},"Clears the bar at today\'s growth","Falls short at today\'s growth")', BOLD)

s = t + 6
put(ws, f"A{s}", "Snapshot: growth needed under other assumptions (values from the Python model, Dec 2, 2026 — "
                 "they do NOT update; change Inputs to test live)", BOLD)
hdr(ws, s + 1, ["Scenario", "Growth needed per year"])
snap = [
    ("Base case", m.growth_needed()[0]),
    ("8% required return", m.growth_needed(r=0.08)[0]),
    ("12% required return", m.growth_needed(r=0.12)[0]),
    ("Capex keeps growing 20% a year", m.growth_needed(m.default_vintages(growth=0.20))[0]),
    ("New revenue earns a 40% margin", m.growth_needed(margin=0.40)[0]),
    ("Chips obsolete in 3 years", m.growth_needed(server_life=3)[0]),
]
for i, (label, v) in enumerate(snap, start=s + 2):
    put(ws, f"A{i}", label)
    put(ws, f"B{i}", v, BLUE, PCT, "Hardcoded snapshot from model/breakeven.py growth_needed()")

# ---------------------------------------------------------------- Sources
ws = wb.create_sheet("Sources")
ws["A1"].value, ws["A1"].font = "Sources (verified Nov 30, 2026)", TITLE
ws.column_dimensions["A"].width = 46
ws.column_dimensions["B"].width = 110
src_rows = [
    ("Amazon 2026 capex, AWS Q3 2026 sales and operating income", "https://www.sec.gov/Archives/edgar/data/0001018724/000101872426000038/amzn-20260930xex991.htm"),
    ("AWS Q3 2026 depreciation (segment note)", "https://www.sec.gov/Archives/edgar/data/0001018724/000101872426000040/amzn-20260930.htm"),
    ("Alphabet 2026 capex, Google Cloud Q3 revenue, 65/35 server split", "https://s206.q4cdn.com/479360582/files/doc_events/2026/Oct/28/2026_Q3_Earnings_Transcript.pdf"),
    ("Microsoft calendar-2026 capex (CFO)", "https://microsoft.com/en-us/investor/events/fy-2027/earnings-fy-2027-q1"),
    ("Microsoft Azure Q3 revenue ($33,165M)", "https://www.microsoft.com/en-us/investor/earnings/fy-2027-q1/press-release-webcast"),
    ("Meta 2026 capex", "https://investor.atmeta.com/investor-news/press-release-details/2026/Meta-Reports-Third-Quarter-2026-Results/default.aspx"),
    ("Amazon 2025 capex", "https://ir.aboutamazon.com/news-release/news-release-details/2026/Amazon-com-Announces-Fourth-Quarter-Results/default.aspx"),
    ("Alphabet 2025 capex and server life (10-K)", "https://www.sec.gov/Archives/edgar/data/1652044/000165204426000018/goog-20251231.htm"),
    ("Meta server life and servers vs. buildings (10-K)", "https://www.sec.gov/Archives/edgar/data/1326801/000162828026003942/meta-20251231.htm"),
    ("Amazon server life change (FY2024 10-K)", "https://www.sec.gov/Archives/edgar/data/1018724/000101872425000004/amzn-20241231.htm"),
    ("AWS 2024 sales", "https://www.nasdaq.com/press-release/amazoncom-announces-fourth-quarter-results-2025-02-06"),
    ("Website (calculator and conclusion)", "https://blakedjoplin.github.io/Fin_Case_Study_FL2026/"),
    ("Code", "https://github.com/blakedjoplin/Fin_Case_Study_FL2026"),
]
hdr(ws, 3, ["What", "Link"])
for i, (a, b) in enumerate(src_rows, start=4):
    put(ws, f"A{i}", a)
    c = put(ws, f"B{i}", b, Font(name=F, color="0563C1", underline="single"))
    c.hyperlink = b

for sh in wb.worksheets:
    sh.sheet_view.showGridLines = sh.title not in ("How to use",)
    sh.freeze_panes = None
wb["Inputs"].sheet_properties.tabColor = "0000FF"
wb.active = 1
OUT.parent.mkdir(exist_ok=True)
wb.save(OUT)
print("wrote", OUT, "| multi-year revenue rows", MY_REV)
