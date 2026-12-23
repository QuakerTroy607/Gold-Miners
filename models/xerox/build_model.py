"""Builds xerox_distressed_model.xlsx. All model logic is written as live Excel formulas.
Usage: python3 build_model.py [out.xlsx]"""
import sys
from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
from openpyxl.utils import get_column_letter as L
from openpyxl.chart.series import SeriesLabel
from openpyxl.chart.data_source import StrRef
from openpyxl.chart import LineChart, BarChart, Reference, Series
from openpyxl.worksheet.datavalidation import DataValidation
from openpyxl.formatting.rule import CellIsRule, FormulaRule

OUT = sys.argv[1] if len(sys.argv) > 1 else "xerox_distressed_model.xlsx"
wb = Workbook()
NAVY = "1F3864"
def font(color="000000", b=False, i=False, sz=10): return Font(name="Arial", size=sz, bold=b, italic=i, color=color)
BLUE, GREEN = "0000FF", "008000"
YEL = PatternFill("solid", fgColor="FFFF00"); HDR = PatternFill("solid", fgColor=NAVY)
SUB = PatternFill("solid", fgColor="D9E1F2"); HIST = PatternFill("solid", fgColor="F2F2F2")
TOP = Border(top=Side(style="thin"))
N0, D2 = '#,##0;(#,##0);"-"', '$#,##0.00;($#,##0.00);"-"'
PCT, X1, X2 = '0.0%;(0.0%);"-"', '0.0"x";(0.0"x");"-"', '0.00"x"'

def put(ws, ref, v, fmt=None, kind=None, b=False, i=False, fill=None, wrap=False):
    c = ws[ref]; c.value = v
    if kind is None:
        if isinstance(v, str) and v.startswith("="): kind = "link" if "!" in v else "calc"
        else: kind = "text"
    c.font = font({"input": BLUE, "link": GREEN}.get(kind, "000000"), b, i)
    if fmt: c.number_format = fmt
    if kind == "input" and fill is None: fill = YEL
    if fill: c.fill = fill
    if wrap: c.alignment = Alignment(wrap_text=True, vertical="top")
    return c
def title(ws, t, sub):
    ws["A1"].value = t; ws["A1"].font = font(NAVY, True, sz=14)
    ws["A2"].value = sub; ws["A2"].font = font("595959", i=True)
    ws.sheet_view.showGridLines = False
def header(ws, r, vals, c0=1):
    for k, v in enumerate(vals):
        c = ws.cell(r, c0 + k, v); c.font = font("FFFFFF", True); c.fill = HDR
        c.alignment = Alignment(horizontal="left" if c0 + k == 1 else "center", vertical="center", wrap_text=True)
def section(ws, r, t, last):
    for c in range(1, last + 1): ws.cell(r, c).fill = SUB
    ws.cell(r, 1, t).font = font(NAVY, True)

# ---------------------------------------------------------------- timeline
HQ = ["4Q25", "1Q26", "2Q26", "3Q26"]
PQ = ["4Q26"] + [f"{q}Q{y}" for y in (27, 28, 29, 30) for q in (1, 2, 3, 4)]
NP = len(PQ); C0 = 7                      # first projection column = G
PC = [L(C0 + k) for k in range(NP)]; HC = ["C", "D", "E", "F"]; LASTC = PC[-1]
YRS = [2026, 2027, 2028, 2029, 2030]

S = wb.active; S.title = "Summary"
SC, RV, WL, RS, DB = [wb.create_sheet(n) for n in ("Scenarios", "Rev_Cases", "Wall_Cases", "Restr_Cases", "Debt")]
CASES = ["C1", "C2", "C3", "C4", "C5", "C6"]
CW = [wb.create_sheet(n) for n in CASES]
RC, MK, HI, SN, CK, SR = [wb.create_sheet(n) for n in ("Recovery", "Market", "Historicals", "Sensitivity", "Checks", "Sources")]

# ---------------------------------------------------------------- Scenarios
ws = SC
title(ws, "Scenario control panel", "Each case combines one option from each of three independent axes. All six cases calculate live, side by side. Yellow cells with blue text are inputs.")
header(ws, 4, ["Case", "Name", "Revenue option (1-3)", "Debt wall option (1-3)", "Restructuring option (1-3)", "Growth overlay (pp per year)", "Forced filing quarter (blank = auto)", "Revenue", "Debt wall", "Restructuring"])
cases = [("Stabilise + extend", 1, 2, 1), ("Managed decline, run into wall", 2, 1, 1), ("Managed decline + discounted uptier", 2, 3, 1),
         ("Managed decline + prearranged Ch.11", 2, 1, 2), ("Accelerated decline + free-fall Ch.11", 3, 1, 3), ("Custom: accelerated decline + uptier", 3, 3, 1)]
for k, (n, a, b, c) in enumerate(cases):
    r = 5 + k
    put(ws, f"A{r}", CASES[k], b=True); put(ws, f"B{r}", n, kind="input")
    for col, v in zip("CDE", (a, b, c)): put(ws, f"{col}{r}", v, "0", "input")
    put(ws, f"F{r}", 0, '0.0%', "input"); put(ws, f"G{r}", None, "@", "input")
    put(ws, f"H{r}", f"=INDEX($B$15:$B$17,C{r})"); put(ws, f"I{r}", f"=INDEX($C$15:$C$17,D{r})"); put(ws, f"J{r}", f"=INDEX($D$15:$D$17,E{r})")
dv = DataValidation(type="list", formula1='"1,2,3"', allow_blank=False); ws.add_data_validation(dv); dv.add("C5:E10")
dvq = DataValidation(type="list", formula1=f"=Debt!$G$4:${LASTC}$4", allow_blank=True); ws.add_data_validation(dvq); dvq.add("G5:G10")
section(ws, 13, "Option library (names)", 10); header(ws, 14, ["#", "Revenue trajectory", "Debt wall strategy", "Restructuring path"])
lib = [("Stabilisation", "Run to maturity, no market access", "None (show the funding gap)"),
       ("Managed decline", "Amend & extend at par", "Prearranged Chapter 11"), ("Accelerated decline", "Discounted uptier exchange", "Free-fall Chapter 11")]
for k, t in enumerate(lib):
    put(ws, f"A{15+k}", k + 1, "0")
    for col, v in zip("BCD", t): put(ws, f"{col}{15+k}", v, kind="input")
section(ws, 19, "Global assumptions", 10); header(ws, 20, ["Assumption", "Value", "Basis"])
G = {}
glob = [
 ("sofr", "SOFR", 0.0365, '0.00%', "Assumption. Term Loan B stated 7.71% at 12/31/25 less 4.00% spread implies about 3.7%"),
 ("mincash", "Minimum operating cash ($mm)", 300, N0, "Assumption. Global working capital float; unrestricted cash was $412mm at 9/30/26"),
 ("trig", "Filing trigger: liquidity after the quarter's maturities below ($mm)", 350, N0, "Assumption. Boards usually file with runway left, not at zero"),
 ("ebadd", "Depreciation add-back in company-style adj. EBITDA ($mm/yr)", 45, N0, "Calibrated so leverage matches the company's 5.4x (3Q26) and about 5.6x (year-end guidance)"),
 ("noncash", "Other non-cash add-backs in cash flow: stock comp, other depreciation ($mm/yr)", 75, N0, "9M26 stock comp $29mm; PP&E depreciation $65mm, part of which is in the line above"),
 ("capex", "Capex incl. software (% of revenue)", 0.0123, '0.00%', "9M26: ($39mm + $31mm) / $5,636mm"),
 ("othfin", "Other cash financing costs: ABL fees, swaps, sale of receivables ($mm/yr)", 30, N0, "Assumption. 3Q26 reported interest $110mm exceeds coupons; balance treated as non-cash amortisation"),
 ("finrate", "Financing interest already charged inside adj. operating income (% of finance-asset debt)", 0.0525, '0.00%', "3Q26 cost of financing $17mm x 4 / $1,296mm"),
 ("findebt", "Finance-asset debt / net finance receivables", 1.072, '0.000"x"', "3Q26: $1,296mm / $1,209mm"),
 ("nwc", "Net working capital released as revenue falls (% of change in LTM revenue)", 0.096, PCT, "3Q26: ($1,153 AR + $1,063 inventory - $1,484 AP) / LTM revenue"),
 ("s1", "Seasonal working capital: Q1 ($mm)", -130, N0, "Assumption. Q1 is the weak quarter: 1Q26 operating cash flow ($144mm), 1Q25 ($89mm)"),
 ("s2", "Seasonal working capital: Q2 ($mm)", -10, N0, "Assumption"), ("s3", "Seasonal working capital: Q3 ($mm)", 10, N0, "Assumption"),
 ("s4", "Seasonal working capital: Q4 ($mm)", 130, N0, "Assumption. 4Q25 free cash flow was +$184mm. The four quarters sum to zero"),
 ("fcf9m", "9M26 actual free cash flow ($mm)", -147, N0, "Operating cash flow ($77mm) less capex $39mm and software $31mm"),
 ("rev9m", "9M26 actual revenue ($mm)", 5636, N0, "10-Q 9/30/26"),
 ("cash0", "Unrestricted cash at 9/30/26 ($mm)", 412, N0, "10-Q 9/30/26. Excludes $118mm restricted cash"),
 ("finrec0", "Net finance receivables at 9/30/26 ($mm)", 1209, N0, "10-Q 9/30/26"),
 ("ablbb", "ABL borrowing availability before letters of credit ($mm)", 366, N0, "10-Q, as of 11/5/26. Commitments are $425mm"),
 ("abllc", "Letters of credit under ABL ($mm)", 66, N0, "10-Q, as of 11/5/26"),
 ("ablsp", "ABL spread over SOFR", 0.02, '0.00%', "Assumption"),
 ("ablmat", "ABL maturity (quarter)", "2Q28", "@", "Earlier of 5/22/28 and 91 days before Material Springer Debt matures"),
 ("seccap", "Indenture limit on secured debt ($mm)", 2000, N0, "10-Q describes a $2.0bn limit incl. ABL under certain senior note indentures. Definitions need counsel review"),
 ("sh", "Common shares, pro forma for exchange (mm)", 137.08, '0.00', "133.209mm at 10/30/26 + 3.872mm issued 11/13/26"),
 ("pref", "Preferred stock ($mm)", 214, N0, "10-Q 9/30/26 mezzanine equity. Dividends suspended October 2026"),
]
for k, (key, n, v, f, src) in enumerate(glob):
    r = 21 + k; put(ws, f"A{r}", n); put(ws, f"B{r}", v, f, "input"); put(ws, f"C{r}", src, i=True); G[key] = f"Scenarios!$B${r}"
for c, w in zip("ABCDEFGHIJ", (62, 38, 34, 34, 26, 16, 18, 24, 34, 28)): ws.column_dimensions[c].width = w
ws.row_dimensions[4].height = 45

# ---------------------------------------------------------------- Rev_Cases (option x year blocks)
ws = RV
title(ws, "Axis 1: organic revenue trajectory and operating assumptions", "Years 2027-2030 are modelled quarterly as year-over-year growth on the same quarter. The 2026 column applies to 4Q26 only.")
RB = {}
g26e, g26p, g26i = -0.03, -0.04, 0.0
blocks = [
 ("gE", "Equipment sales growth", PCT, [[g26e, -.01, .0, .005, .005], [g26e, -.04, -.04, -.035, -.035], [g26e, -.10, -.07, -.05, -.04]], "3Q26 +2.6% y/y; 1Q26 -2.3% pro forma; midrange installs -20%"),
 ("gP", "Print post-sale growth", PCT, [[g26p, -.03, -.02, -.015, -.01], [g26p, -.05, -.05, -.045, -.045], [g26p, -.085, -.07, -.055, -.045]], "3Q26 -4.5% y/y; ex-Lexmark -5.2% 1Q26 and -6.8% 2Q26. Annuity stream: the key driver"),
 ("gI", "IT Solutions growth", PCT, [[g26i, .02, .03, .03, .03], [g26i, -.02, .0, .0, .0], [g26i, -.10, -.05, -.02, .0]], "3Q26 -17.3% y/y against large prior-year public sector rollouts"),
 ("dec", "Decremental margin on lost revenue", PCT, [[0, .22, .22, .22, .22], [0, .25, .25, .25, .25], [0, .25, .25, .25, .25]], "Assumption. Print gross margin 30.6% in 3Q26, less partial variable opex"),
 ("sav", "Net cost savings and synergies ($mm in year)", N0, [[0, 160, 90, 50, 30], [0, 130, 80, 65, 55], [0, 130, 130, 90, 65]], "Assumption. Lexmark synergies plus Reinvention, net of wage inflation"),
 ("inp", "Input cost and tariff headwind ($mm in year)", N0, [[0, -50, -10, 0, 0], [0, -70, -15, -10, -10], [0, -90, -20, -10, -10]], "Management expects input costs (memory, oil) to be a larger headwind in 2027 than 2026"),
 ("rec", "Finance receivable run-off (% of opening balance per year)", PCT, [[.12, .08, .06, .05, .04], [.12, .12, .10, .09, .08], [.12, .15, .14, .12, .10]], "Balance fell from $1,402mm to $1,209mm in 9M26. A finite source of cash"),
 ("pen", "Pension and retiree health cash ($mm)", N0, [[160, 145, 140, 135, 130], [160, 150, 150, 145, 140], [160, 160, 160, 155, 150]], "10-Q guides about $160mm for 2026. Later years are assumptions"),
 ("rst", "Restructuring cash ($mm)", N0, [[80, 70, 50, 35, 30], [80, 80, 65, 55, 50], [80, 100, 90, 70, 50]], "9M26 $60mm paid; reserve $139mm at 9/30/26"),
 ("tax", "Cash taxes ($mm)", N0, [[65, 65, 65, 65, 65], [65, 60, 60, 55, 55], [65, 50, 45, 45, 45]], "2025 and 2024: $65mm paid each year"),
 ("trd", "Trade credit contraction ($mm in year)", N0, [[0, 0, 0, 0, 0], [0, 0, -40, 0, 0], [0, -75, -75, 0, 0]], "Assumption. Payables are $1,484mm, so tighter terms move cash quickly"),
 ("oth", "Delayed tariff refunds and other one-offs ($mm)", N0, [[0, 25, 0, 0, 0], [0, 25, 0, 0, 0], [0, 25, 0, 0, 0]], "Assumption. Guidance cut cites receipts slipping to 2027. $80mm of claims were already sold"),
 ("aoi4", "4Q26 adjusted operating income ($mm)", N0, [[70, None, None, None, None], [62, None, None, None, None], [50, None, None, None, None]], "Guidance $450-475mm less $400mm earned in 9M26 = $50-75mm"),
 ("fcf26", "FY26 free cash flow target ($mm)", N0, [[75, None, None, None, None], [50, None, None, None, None], [10, None, None, None, None]], "Guidance $50-100mm. Needs +$197-247mm in 4Q26; 4Q25 delivered +$184mm"),
]
r = 4
for key, n, f, rows, src in blocks:
    header(ws, r, [n, "Option", "Name", "4Q26 / FY26", 2027, 2028, 2029, 2030, "Basis"])
    for k in range(3):
        rr = r + 1 + k; put(ws, f"B{rr}", k + 1, "0"); put(ws, f"C{rr}", f"=Scenarios!$B${15+k}")
        for j, v in enumerate(rows[k]):
            if v is not None: put(ws, f"{L(4+j)}{rr}", v, f, "input")
    put(ws, f"I{r+1}", src, i=True); RB[key] = f"Rev_Cases!$D${r+1}:$H${r+3}"; r += 5
for c, w in zip("ABCDEFGHI", (52, 8, 24, 13, 11, 11, 11, 11, 90)): ws.column_dimensions[c].width = w
ws.freeze_panes = "D4"

# ---------------------------------------------------------------- Debt
ws = DB
title(ws, "Debt stack at 9/30/26 and contractual maturity schedule ($mm principal)", "Tranche principal ties to the 10-Q total of $4,348mm. Quarterly timing is reconstructed from disclosed annual ladders: see notes below.")
put(ws, "A4", "Quarter", b=True)
for k, q in enumerate(PQ):
    c = ws[f"{PC[k]}4"]; c.value = q
header(ws, 4, ["Contractual principal payments", "9/30/26 principal", "Exchange 11/13/26", "Pro forma", "Rate", "Maturity"] + PQ + ["After 4Q30", "Check"])
TR = [ # key, name, principal, exch, rate, maturity, schedule
 ("TLB", "Term Loan B (1L, S+400)", 705, 0, f"={G['sofr']}+0.04", "Nov-29", {**{f"{q}Q27": 13 for q in (1,2,3,4)}, **{f"{q}Q28": 22.75 for q in (1,2,3,4)}, "1Q29": 22.75, "2Q29": 22.75, "3Q29": 22.75, "4Q29": 493.75}),
 ("FLN", "10.25% first lien notes", 400, 121.086, 0.1025, "Oct-30", {"4Q30": 521.086}),
 ("SLN", "13.50% second lien notes", 494, 0, 0.135, "Apr-31", {}),
 ("JVT", "IPCo JV term loan (TPG, S+812.5)", 405, 0, f"={G['sofr']}+0.08125", "Feb-31", {"4Q26": 20, **{f"{q}Q{y}": 20 for y in (27, 28) for q in (1,2,3,4)}, **{f"{q}Q29": 11 for q in (1,2,3,4)}, **{f"{q}Q30": 4.5 for q in (1,2,3,4)}}),
 ("JVP", "IPCo JV Class A units and other", 46, 0, 0.12, "Feb-31", {}),
 ("N28", "5.50% senior notes", 556, -173.679, 0.055, "Aug-28", {"3Q28": 382.321}),
 ("N29", "8.875% senior notes", 500, 0, 0.08875, "Nov-29", {"4Q29": 500}),
 ("N13", "13.00% senior notes (instalments)", 250, 0, 0.13, "2030", {"3Q27": 25, "3Q28": 25, "3Q29": 31, "3Q30": 169}),
 ("CVT", "3.75% convertible notes", 392, 0, 0.0375, "Mar-30", {"1Q30": 392}),
 ("LEG", "Legacy Corp 4.80% 2035 / 6.75% 2039", 600, 0, "=(250*0.048+350*0.0675)/600", "2035 / 2039", {}),
]
TK = [t[0] for t in TR]; DR = {}; DO = {}; NT = len(TR); AFT = L(C0 + NP); CHK = L(C0 + NP + 1)
for k, (key, n, p, x, rate, mat, sch) in enumerate(TR):
    r = 5 + k; DR[key] = r; DO[key] = 20 + k
    put(ws, f"A{r}", n); put(ws, f"B{r}", p, N0, "input"); put(ws, f"C{r}", x, N0, "input"); put(ws, f"D{r}", f"=B{r}+C{r}", N0)
    put(ws, f"E{r}", rate, '0.00%', "input" if not isinstance(rate, str) else None); put(ws, f"F{r}", mat)
    for j, q in enumerate(PQ): put(ws, f"{PC[j]}{r}", sch.get(q, 0), N0, "input", fill=PatternFill())
    put(ws, f"{AFT}{r}", f"=D{r}-SUM(G{r}:{LASTC}{r})", N0); put(ws, f"{CHK}{r}", f'=IF({AFT}{r}>=-0.5,"OK","ERROR")')
r = 5 + NT; TOTR = r
put(ws, f"A{r}", "Total principal", b=True)
for c in ["B", "C", "D"] + PC + [AFT]: put(ws, f"{c}{r}", f"=SUM({c}5:{c}{r-1})", N0, b=True).border = TOP
put(ws, f"A{r+1}", "Reported principal, 10-Q 9/30/26"); put(ws, f"B{r+1}", 4348, N0, "input"); put(ws, f"C{r+1}", f"=B{r}-B{r+1}", N0); put(ws, f"D{r+1}", "<- difference, should be zero")
header(ws, 19, ["Contractual opening balance (drives pro rata payments on holdouts)", "", "", "", "", ""] + PQ)
for key in TK:
    r, o = DR[key], DO[key]; put(ws, f"A{o}", f"=A{r}")
    for j, c in enumerate(PC): put(ws, f"{c}{o}", f"=$D{r}" if j == 0 else f"={PC[j-1]}{o}-{PC[j-1]}{r}", N0)
section(ws, 32, "Maturity wall by year ($mm, pro forma for the November 2026 exchange)", 12)
header(ws, 33, ["Class", "4Q26", 2027, 2028, 2029, 2030, "2031+"])
grp = [("IPCo JV", ["JVT", "JVP"]), ("First lien", ["TLB", "FLN"]), ("Second lien", ["SLN"]), ("Unsecured", ["N28", "N29", "N13", "CVT", "LEG"])]
for k, (n, ks) in enumerate(grp):
    r = 34 + k; put(ws, f"A{r}", n)
    for j in range(5):
        a, b = (0, 0) if j == 0 else (1 + 4*(j-1), 4*j)
        put(ws, f"{L(2+j)}{r}", "=" + "+".join(f"SUM({PC[a]}{DR[x]}:{PC[b]}{DR[x]})" for x in ks), N0)
    put(ws, f"G{r}", "=" + "+".join(f"{AFT}{DR[x]}" for x in ks), N0)
put(ws, "A38", "Total", b=True)
for c in "BCDEFG": put(ws, f"{c}38", f"=SUM({c}34:{c}37)", N0, b=True).border = TOP
put(ws, "A39", "Reported ladder before exchange (third-party extract of 10-Q)"); put(ws, "D39", 752, N0, "input"); put(ws, "E39", 1137, N0, "input"); put(ws, "C39", 157, N0, "input")
put(ws, "A40", "Difference after removing the exchange"); put(ws, "C40", "=C38-C39", N0); put(ws, "D40", f"=D38-D39-C{DR['N28']}", N0); put(ws, "E40", "=E38-E39", N0)
notes = ["How the schedule was built: the 10-Q debt table itself could not be opened from this environment, so tranche balances come from the 3Q26 deck and 10-Q extracts and are cross-checked by issuer.",
 "Issuer check at 6/30/26: Holdings $1,706mm, Corp $2,199mm, other subsidiaries $452mm. Corp here = 705 + 400 + 494 + 250 + 350 = $2,199mm.",
 "The 13.00% notes' instalments ($25 / $25 / $31 / $169mm) are inferred from the FY25 10-K Holdings ladder ($125 / $25 / $775 / $531 / $569mm). The quarter within each year is assumed.",
 "Term Loan B amortisation ($52mm 2027, $91mm 2028) is inferred from the consolidated ladder less Holdings. JV sweeps are the residual ($80mm a year in 2027-28).",
 "The ABL was undrawn at 9/30/26 and $75mm was drawn at 11/5/26. The model revolves it automatically, so it is not in this table."]
for k, t in enumerate(notes): put(ws, f"A{42+k}", t, i=True)
ws.column_dimensions["A"].width = 58
for c in range(2, C0 + NP + 2): ws.column_dimensions[L(c)].width = 11
ws.freeze_panes = "B5"

# ---------------------------------------------------------------- Wall_Cases
ws = WL
title(ws, "Axis 2: debt wall strategy", "Participation is the share of each tranche that takes the deal. Holdouts are paid in cash at their contractual maturity.")
header(ws, 4, ["Parameter", "Unit"] + ["1", "2", "3"] + ["Basis"])
for k in range(3): put(ws, f"{'CDE'[k]}5", f"=Scenarios!$C${15+k}", b=True, wrap=True)
W = {}
wrows = [("abl", "ABL extended beyond 2Q28 (1 = yes)", "0", 0, 1, 1, "The ABL springs ahead of the 2028 notes, so extension depends on dealing with them first"),
 ("qU", "Unsecured transaction quarter", "@", "4Q30", "1Q28", "3Q27", "November 2026 precedent addressed 31% of the 2028 notes. Option 1 has zero participation"),
 ("qS", "First lien transaction quarter", "@", "4Q30", "1Q29", "1Q29", "Ahead of the November 2029 term loan maturity"),
 ("cN", "Coupon on new notes issued to unsecured holders", '0.00%', 0, .13, .1025, "Uptier uses the 10.25% precedent. Par extension assumes a second-lien-like 13%"),
 ("cX", "Coupon on extended first lien debt", '0.00%', 0, .11, .11, "Assumption"),
 ("fee", "Fees and expenses (% of face exchanged)", PCT, 0, .02, .025, "Assumption"),
 ("p_TLB", "Participation: Term Loan B", PCT, 0, .95, .95, "Assumption. A majority of lenders is in a co-op"),
 ("p_FLN", "Participation: 10.25% first lien notes", PCT, 0, .95, .95, "Assumption"),
 ("p_SLN", "Participation: 13.50% second lien notes", PCT, 0, 0, 0, "Matures after the model horizon"),
 ("p_N28", "Participation: 5.50% 2028 notes", PCT, 0, .90, .85, "Assumption"),
 ("p_N29", "Participation: 8.875% 2029 notes", PCT, 0, .85, .80, "Assumption"),
 ("p_N13", "Participation: 13.00% notes", PCT, 0, .85, .75, "Assumption"),
 ("p_CVT", "Participation: 3.75% convertible notes", PCT, 0, .85, .75, "Assumption"),
 ("p_LEG", "Participation: legacy 2035 / 2039", PCT, 0, 0, .50, "Assumption"),
 ("x_TLB", "New debt per $1 of face: Term Loan B", '0.00', 1, 1, 1, "Par"), ("x_FLN", "New debt per $1 of face: first lien notes", '0.00', 1, 1, 1, "Par"),
 ("x_SLN", "New debt per $1 of face: second lien notes", '0.00', 1, 1, 1, "Par"),
 ("x_N28", "New debt per $1 of face: 2028 notes", '0.00', 1, 1, .69, "November 2026 terms: $690 new first lien notes + $60 stock per $1,000"),
 ("x_N29", "New debt per $1 of face: 2029 notes", '0.00', 1, 1, .40, "Assumption. Quoted near 8 on 12/18/26 (18 in late October)"),
 ("x_N13", "New debt per $1 of face: 13.00% notes", '0.00', 1, 1, .45, "Assumption"), ("x_CVT", "New debt per $1 of face: convertible notes", '0.00', 1, 1, .40, "Assumption"),
 ("x_LEG", "New debt per $1 of face: legacy notes", '0.00', 1, 1, .25, "Assumption. 2039s quoted near 9 on 12/9/26")]
for k, (key, n, f, a, b, c, src) in enumerate(wrows):
    r = 6 + k; W[key] = r; put(ws, f"A{r}", n)
    for col, v in zip("CDE", (a, b, c)): put(ws, f"{col}{r}", v, f, "input")
    put(ws, f"F{r}", src, i=True)
for c, w in zip("ABCDEF", (50, 6, 22, 22, 22, 95)): ws.column_dimensions[c].width = w
ws.row_dimensions[5].height = 30; ws.freeze_panes = "C6"

# ---------------------------------------------------------------- Restr_Cases
ws = RS
title(ws, "Axis 3: restructuring path", "Chapter 11 files automatically when liquidity after the coming quarter's maturities drops below the trigger, or in the quarter forced on the Scenarios tab.")
header(ws, 4, ["Parameter", "Unit", "1", "2", "3", "Basis"])
for k in range(3): put(ws, f"{'CDE'[k]}5", f"=Scenarios!$D${15+k}", b=True, wrap=True)
X = {}
rrows = [("on", "Chapter 11 available (1 = yes)", "0", 0, 1, 1, "Option 1 lets cash go negative to show the size of the gap"),
 ("dur", "Quarters in court", "0", 0, 2, 5, "Assumption. Prearranged about 6 months; free-fall about 15 months"),
 ("dip", "DIP facility ($mm)", N0, 0, 400, 600, "Assumption"), ("dipr", "DIP interest rate", PCT, 0, .115, .135, "Assumption"),
 ("fees", "Professional fees ($mm per quarter)", N0, 0, 45, 55, "Assumption"),
 ("vend", "Vendor contraction on filing ($mm)", N0, 0, 100, 225, "Assumption. 7% and 15% of $1,484mm payables"),
 ("shock", "Revenue lost on filing", PCT, 0, .03, .08, "Assumption. Enterprise and government customers re-tender multi-year contracts"),
 ("rej", "Annual savings from contract rejection ($mm)", N0, 0, 40, 80, "Assumption"),
 ("ap", "First lien adequate protection paid (1 = yes)", "0", 0, 1, 1, "Assumption. Second lien and unsecured interest stops on filing"),
 ("exl", "Exit corporate debt incl. JV (x LTM EBITDA)", X1, 0, 2.5, 1.75, "Assumption"), ("exr", "Exit debt interest rate", PCT, 0, .105, .12, "Assumption"),
 ("exrec", "Exit financing raised against receivables (% of net book)", PCT, 0, .75, .65, "Assumption. Securitisation-style facility, in line with separate valuation of the finance book"),
 ("mult", "Enterprise value multiple (x EBITDA)", X1, 3.5, 3.0, 2.25, "Assumption. See Market tab for the multiple implied by quoted prices"),
 ("radv", "Value of finance receivables (% of net book)", PCT, .85, .80, .70, "Assumption. Valued separately from core EBITDA"),
 ("unenc", "Value outside the lien package (% of net value)", PCT, .10, .10, .10, "Assumption. Foreign equity and excluded assets. Needs lien review"),
 ("pbo", "Pension and retiree deficit asserted as unsecured claims (%)", PCT, .50, .25, .60, "Assumption. Deficit about $1,227mm. Lower if plans ride through"),
 ("guc", "Other general unsecured claims ($mm)", N0, 150, 100, 500, "Assumption. Trade and rejection damages"),
 ("adm", "Transaction costs (% of value)", PCT, .02, .02, .04, "Assumption. In addition to fees paid in cash during the case")]
for k, (key, n, f, a, b, c, src) in enumerate(rrows):
    r = 6 + k; X[key] = r; put(ws, f"A{r}", n)
    for col, v in zip("CDE", (a, b, c)): put(ws, f"{col}{r}", v, f, "input")
    put(ws, f"F{r}", src, i=True)
r = 6 + len(rrows) + 1; put(ws, f"A{r}", "Pension and retiree deficit at 12/31/25 ($mm)"); put(ws, f"C{r}", 1227, N0, "input"); put(ws, f"F{r}", "FY25 10-K: $1,068mm pension + $159mm retiree health", i=True); PBO = f"Restr_Cases!$C${r}"
r += 1; put(ws, f"A{r}", "Valuation quarter when no filing occurs"); put(ws, f"C{r}", "3Q28", "@", "input"); put(ws, f"F{r}", "Quarter the 2028 notes mature", i=True); VQ = f"Restr_Cases!$C${r}"
for c, w in zip("ABCDEF", (58, 6, 22, 22, 22, 85)): ws.column_dimensions[c].width = w
ws.row_dimensions[5].height = 30

# ---------------------------------------------------------------- case engine
order = []; rowmap = {}
def lay(items):
    r = 4
    for it in items: rowmap[it] = r; r += 1
params = ["oR", "oW", "oX", "ov", "ff"] + ["w_" + k for k in W] + ["r_" + k for k in X]
items = ["q", "yr", "qn", "idx", "yi", "_1", "sP"] + params + ["_2", "sO", "eq", "ps", "its", "revb", "rev", "gT", "ltmr", "aoi", "aoim", "ebitda", "ltme", "_3",
 "sF", "status", "wouldpay", "capt", "olq", "filed", "inch", "emg", "nq", "_4",
 "sCF", "cE", "cNC", "cCX", "cTX", "cPN", "cRS", "cIN", "cOF", "cFA", "cRC", "cNW", "cSE", "cTR", "cOT", "cCH", "cPL", "fcf", "fcfx", "_5",
 "sL", "opc", "lF", "lM", "lE", "lD", "lX", "lA", "clc", "ablcap", "abl", "undr", "liq", "gap", "cgap", "_6", "sEx"] + ["e_" + k for k in TK] + ["nN", "nX", "_7", "sPay"] + ["m_" + k for k in TK] + ["mtot", "_8",
 "sBal"] + ["b_" + k for k in TK] + ["b_NEW", "b_EXT", "b_DIP", "b_EXIT", "b_ABL", "debt", "sec", "headr", "_9", "sInt"] + ["i_" + k for k in TK] + ["i_NEW", "i_EXT", "i_DIP", "i_EXIT", "i_ABL", "itot", "_10",
 "sSt", "frec", "fdebt", "core", "glev", "nlev", "slev", "cov", "fccr"]
lay(items); R = rowmap
LAB = {"q": "Quarter", "yr": "Year", "qn": "Quarter number", "idx": "Projection index", "yi": "Year index", "sP": "Selected assumptions (from the option tabs)",
 "oR": "Revenue option", "oW": "Debt wall option", "oX": "Restructuring option", "ov": "Growth overlay (pp per year)", "ff": "Forced filing index (0 = auto)",
 "sO": "Operating model ($mm)", "eq": "Equipment sales", "ps": "Print post-sale", "its": "IT Solutions (net of eliminations)", "revb": "Revenue before filing impact", "rev": "Total revenue", "gT": "  y/y growth", "ltmr": "LTM revenue",
 "aoi": "Adjusted operating income, ex tariff refunds", "aoim": "  margin", "ebitda": "Adj. EBITDA, ex tariff refunds", "ltme": "LTM adj. EBITDA, ex tariff refunds",
 "sF": "Filing logic", "status": "Status", "wouldpay": "Contractual maturities due, net of exchanges", "capt": "ABL capacity if no filing", "olq": "Opening liquidity less maturities due", "filed": "Filed (1 = yes)", "inch": "In Chapter 11", "emg": "Emerges this quarter", "nq": "Quarters since filing",
 "sCF": "Free cash flow ($mm)", "cE": "Adj. EBITDA", "cNC": "Other non-cash items", "cCX": "Capex and software", "cTX": "Cash taxes", "cPN": "Pension and retiree health", "cRS": "Restructuring", "cIN": "Coupon interest", "cOF": "Other cash financing costs", "cFA": "Add back: financing interest already in operating income", "cRC": "Finance receivable run-off", "cNW": "Working capital released", "cSE": "Seasonal working capital", "cTR": "Trade credit contraction", "cOT": "Delayed tariff refunds and other", "cCH": "Chapter 11: fees and vendor contraction", "cPL": "4Q26 bridge to FY26 guidance", "fcf": "Free cash flow", "fcfx": "Free cash flow before receivable run-off",
 "sL": "Cash and liquidity ($mm)", "opc": "Opening cash", "lF": "Free cash flow", "lM": "Scheduled debt payments", "lE": "Exchange fees", "lD": "DIP proceeds", "lX": "Exit: DIP and ABL not covered by exit debt", "lA": "ABL draw / (repayment)", "clc": "Closing cash (negative = unfunded)", "ablcap": "ABL capacity after letters of credit", "abl": "ABL balance", "undr": "Undrawn ABL", "liq": "Total liquidity", "gap": "Funding gap to minimum cash", "cgap": "Quarter has a gap (1 = yes)",
 "sEx": "Face amount exchanged ($mm)", "nN": "New notes issued to unsecured holders", "nX": "Extended first lien debt issued", "sPay": "Contractual maturities due, net of exchanges ($mm)", "mtot": "Total due",
 "sBal": "Closing principal ($mm)", "b_NEW": "New exchange notes", "b_EXT": "Extended first lien debt", "b_DIP": "DIP facility", "b_EXIT": "Exit debt", "b_ABL": "ABL", "debt": "Total debt", "sec": "Secured debt excl. JV", "headr": "Headroom to $2.0bn secured debt limit",
 "sInt": "Coupon interest ($mm)", "i_NEW": "New exchange notes", "i_EXT": "Extended first lien debt", "i_DIP": "DIP facility", "i_EXIT": "Exit debt", "i_ABL": "ABL", "itot": "Total coupon interest",
 "sSt": "Credit statistics", "frec": "Net finance receivables", "fdebt": "Debt supporting finance assets", "core": "Core debt", "glev": "Core debt / LTM EBITDA", "nlev": "Net core debt / LTM EBITDA", "slev": "Secured debt incl. JV / LTM EBITDA", "cov": "LTM EBITDA / LTM coupon interest", "fccr": "LTM free cash flow / total debt"}
for k, *rest in wrows: LAB["w_" + k] = rest[0]
for k, *rest in rrows: LAB["r_" + k] = rest[0]
for t in TR: LAB["e_"+t[0]] = LAB["m_"+t[0]] = LAB["b_"+t[0]] = LAB["i_"+t[0]] = t[1]
hist = {"eq": [485, 378, 387, 393], "ps": [1388, 1314, 1346, 1295], "its": [155, 154, 189, 180], "aoi": [101, 72, 99, 124]}
SECUR = {"TLB", "FLN", "SLN"}; UNS = {"N28", "N29", "N13", "CVT", "LEG"}; JV = {"JVT", "JVP"}; EXCH = [k for k in TK if k not in JV]
ANN = {k: L(C0 + NP + 1 + j) for j, k in enumerate(YRS)}
SUMROWS = ["eq","ps","its","rev","aoi","ebitda","cE","cNC","cCX","cTX","cPN","cRS","cIN","cOF","cFA","cRC","cNW","cSE","cTR","cOT","cCH","cPL","fcf","fcfx","lF","lM","lE","lD","lX","lA","itot","mtot","nN","nX"]
ENDROWS = ["clc","abl","undr","liq","debt","sec","headr","frec","fdebt","core","glev","nlev","slev","cov","ltme","fccr"] + ["b_"+k for k in TK] + ["b_NEW","b_EXT","b_DIP","b_EXIT","b_ABL"]

def engine(ws, k):
    sr = 5 + k; P = lambda key: f"$C${R[key]}"
    ws["A1"].value = f'="{CASES[k]}: "&Scenarios!$B${sr}'; ws["A1"].font = font(NAVY, True, sz=14)
    ws["A2"].value = "$mm unless stated. Grey = actual quarters. Same formulas on every case tab; change inputs on the option tabs only."; ws["A2"].font = font("595959", i=True)
    ws.sheet_view.showGridLines = False
    for key, r in R.items():
        if key in LAB:
            if key[0] == "s" and len(key) > 1 and key[1].isupper(): section(ws, r, LAB[key], C0 + NP + 5)
            else: put(ws, f"A{r}", LAB[key])
    header(ws, R["q"], ["Quarter", ""] + HQ + PQ + [""] + [f"FY{y%100}E" for y in YRS])
    for j, c in enumerate(HC + PC):
        q = (HQ + PQ)[j]; put(ws, f"{c}{R['yr']}", f"=2000+VALUE(RIGHT({c}{R['q']},2))", "0"); put(ws, f"{c}{R['qn']}", f"=VALUE(LEFT({c}{R['q']},1))", "0")
    for j, y in enumerate(YRS): put(ws, f"{ANN[y]}{R['yr']}", y, "0")
    # parameters
    for key, col in (("oR", "C"), ("oW", "D"), ("oX", "E"), ("ov", "F")): put(ws, f"C{R[key]}", f"=Scenarios!${col}${sr}", PCT if key == "ov" else "0")
    put(ws, f"C{R['ff']}", f'=IF(Scenarios!$G${sr}="",0,IFERROR(MATCH(Scenarios!$G${sr},$G${R["q"]}:${LASTC}${R["q"]},0),0))', "0")
    for key, n, f, *_ in wrows: put(ws, f"C{R['w_'+key]}", f"=INDEX(Wall_Cases!$C${W[key]}:$E${W[key]},{P('oW')})", f)
    for key, n, f, *_ in rrows: put(ws, f"C{R['r_'+key]}", f"=INDEX(Restr_Cases!$C${X[key]}:$E${X[key]},{P('oX')})", f)
    # history
    for key, vals in hist.items():
        for c, v in zip(HC, vals): put(ws, f"{c}{R[key]}", v, N0, "input", fill=HIST)
    for c in HC:
        put(ws, f"{c}{R['revb']}", f"=SUM({c}{R['eq']}:{c}{R['its']})", N0, fill=HIST); put(ws, f"{c}{R['rev']}", f"={c}{R['revb']}", N0, b=True, fill=HIST)
        put(ws, f"{c}{R['aoim']}", f"={c}{R['aoi']}/{c}{R['rev']}", PCT, fill=HIST); put(ws, f"{c}{R['ebitda']}", f"={c}{R['aoi']}+{G['ebadd']}/4", N0, b=True, fill=HIST)
    put(ws, f"F{R['ltmr']}", f"=SUM(C{R['rev']}:F{R['rev']})", N0, fill=HIST); put(ws, f"F{R['ltme']}", f"=SUM(C{R['ebitda']}:F{R['ebitda']})", N0, fill=HIST)
    put(ws, f"F{R['clc']}", f"={G['cash0']}", N0, fill=HIST); put(ws, f"F{R['frec']}", f"={G['finrec0']}", N0, fill=HIST); put(ws, f"F{R['abl']}", 0, N0, "input", fill=HIST)
    for t in TK: put(ws, f"F{R['b_'+t]}", f"=Debt!$D${DR[t]}", N0, fill=HIST)
    for t in ("NEW", "EXT", "DIP", "EXIT", "ABL"): put(ws, f"F{R['b_'+t]}", 0, N0, fill=HIST)
    put(ws, f"F{R['debt']}", f"=SUM(F{R['b_'+TK[0]]}:F{R['b_ABL']})", N0, b=True, fill=HIST)
    put(ws, f"F{R['filed']}", 0, "0", fill=HIST); put(ws, f"F{R['nq']}", 0, "0", fill=HIST)
    allc = HC + PC
    for j, c in enumerate(PC):
        a = allc.index(c); p = allc[a-1]; y4 = allc[a-4]; l0 = allc[a-3]
        ref = lambda key, col=c: f"{col}{R[key]}"
        A = lambda key: f"INDEX({RB[key]},{P('oR')},{c}${R['yi']})"
        def w(key, f, fmt=N0, b=False): put(ws, f"{c}{R[key]}", f, fmt, b=b)
        w("idx", j + 1, "0"); w("yi", f"={ref('yr')}-2025", "0")
        ov = f"+IF({ref('yr')}>2026,{P('ov')},0)"
        w("eq", f"={y4}{R['eq']}*(1+{A('gE')}{ov})"); w("ps", f"={y4}{R['ps']}*(1+{A('gP')}{ov})"); w("its", f"={y4}{R['its']}*(1+{A('gI')}{ov})")
        w("revb", f"=SUM({ref('eq')}:{ref('its')})"); w("rev", f"={ref('revb')}*(1-{P('r_shock')}*{ref('filed')})", b=True)
        w("gT", f"={ref('rev')}/{y4}{R['rev']}-1", PCT); w("ltmr", f"=SUM({l0}{R['rev']}:{ref('rev')})")
        rej = f"+{P('r_rej')}/4*AND({ref('nq')}>=1,{ref('nq')}<=4)"
        w("aoi", f"=IF({ref('idx')}=1,{A('aoi4')},{y4}{R['aoi']}+{A('dec')}*({ref('rev')}-{y4}{R['rev']})+({A('sav')}+{A('inp')})/4){rej}")
        w("aoim", f"={ref('aoi')}/{ref('rev')}", PCT); w("ebitda", f"={ref('aoi')}+{G['ebadd']}/4", b=True); w("ltme", f"=SUM({l0}{R['ebitda']}:{ref('ebitda')})")
        # filing logic
        w("wouldpay", f"={ref('mtot')}"); w("olq", f"={p}{R['clc']}+{ref('capt')}-{p}{R['abl']}-{ref('wouldpay')}")
        matd = f"{ref('idx')}<MATCH({G['ablmat']},$G${R['q']}:${LASTC}${R['q']},0)"
        w("capt", f"=IF(OR({P('w_abl')}=1,{matd}),MAX(0,{G['ablbb']}*{p}{R['ltmr']}/$F${R['ltmr']}-{G['abllc']}),0)")
        w("filed", f"=IF({P('r_on')}=0,0,IF({p}{R['filed']}=1,1,IF({P('ff')}>0,IF({ref('idx')}>={P('ff')},1,0),IF({ref('olq')}<{G['trig']},1,0))))", "0")
        w("nq", f"=IF({ref('filed')}=1,{p}{R['nq']}+1,0)", "0"); w("inch", f"=IF(AND({ref('filed')}=1,{ref('nq')}<={P('r_dur')}),1,0)", "0")
        w("emg", f"=IF(AND({ref('filed')}=1,{ref('nq')}={P('r_dur')}+1),1,0)", "0")
        w("status", f'=IF({ref("inch")}=1,"Ch.11",IF({ref("filed")}=1,"Emerged",IF({ref("gap")}>0,"GAP","Going")))'); ws[ref("status")].alignment = Alignment(horizontal="right")
        # free cash flow
        q = "/4"
        w("cE", f"={ref('ebitda')}"); w("cNC", f"={G['noncash']}/4"); w("cCX", f"=-{G['capex']}*{ref('rev')}"); w("cTX", f"=-{A('tax')}/4"); w("cPN", f"=-{A('pen')}/4"); w("cRS", f"=-{A('rst')}/4")
        w("cIN", f"=-{ref('itot')}"); w("cOF", f"=-{G['othfin']}/4"); w("cFA", f"={G['finrate']}*{p}{R['fdebt']}/4" if j else f"={G['finrate']}*{G['findebt']}*{p}{R['frec']}/4")
        w("cRC", f"={A('rec')}/4*{p}{R['frec']}"); w("cNW", f"=-{G['nwc']}*({ref('ltmr')}-{p}{R['ltmr']})")
        w("cSE", f"=CHOOSE({ref('qn')},{G['s1']},{G['s2']},{G['s3']},{G['s4']})"); w("cTR", f"={A('trd')}/4"); w("cOT", f"={A('oth')}/4")
        w("cCH", f"=-{P('r_fees')}*{ref('inch')}-{P('r_vend')}*AND({ref('filed')}=1,{ref('nq')}=1)")
        w("cPL", f"=IF({ref('idx')}=1,{A('fcf26')}-{G['fcf9m']}-SUM({ref('cE')}:{ref('cCH')}),0)")
        w("fcf", f"=SUM({ref('cE')}:{ref('cPL')})", b=True); w("fcfx", f"={ref('fcf')}-{ref('cRC')}")
        # liquidity
        w("opc", f"={p}{R['clc']}"); w("lF", f"={ref('fcf')}")
        jvp = "+".join(ref("m_"+t) for t in TK if t in JV); oth = "+".join(ref("m_"+t) for t in EXCH)
        w("lM", f"=-({jvp})-({oth})*(1-{ref('filed')})")
        w("lE", f"=-{P('w_fee')}*SUM({ref('e_'+TK[0])}:{ref('e_'+TK[-1])})")
        w("lD", f"={P('r_dip')}*AND({ref('filed')}=1,{ref('nq')}=1)")
        w("lX", f"=-{ref('emg')}*MAX(0,{p}{R['b_DIP']}+{p}{R['abl']}-{ref('b_EXIT')})")
        w("ablcap", f"=IF({ref('filed')}=1,MAX(0,{G['ablbb']}*{p}{R['ltmr']}/$F${R['ltmr']}-{G['abllc']}),{ref('capt')})")
        pre = f"SUM({ref('opc')}:{ref('lX')})-IF({ref('emg')}=1,0,{p}{R['abl']})"
        w("abl", f"=IF({ref('inch')}=1,{p}{R['abl']},MAX(0,MIN({ref('ablcap')},{G['mincash']}-({pre}))))")
        w("lA", f"={ref('abl')}-IF({ref('emg')}=1,0,{p}{R['abl']})")
        w("clc", f"=SUM({ref('opc')}:{ref('lA')})", b=True)
        w("undr", f"=IF({ref('inch')}=1,0,MAX(0,{ref('ablcap')}-{ref('abl')}))"); w("liq", f"={ref('clc')}+{ref('undr')}", b=True)
        w("gap", f"=MAX(0,{G['mincash']}-{ref('clc')})"); w("cgap", f"=IF({ref('gap')}>0.5,1,0)", "0")
        # tranches
        for t in TK:
            b = f"{p}{R['b_'+t]}"; pay = f"IFERROR(Debt!{c}${DR[t]}/Debt!{c}${DO[t]},0)"
            if t in JV:
                w("e_"+t, 0); w("m_"+t, f"={b}*{pay}"); w("b_"+t, f"={b}-{ref('m_'+t)}"); w("i_"+t, f"={b}*Debt!$E${DR[t]}/4"); continue
            qk = "w_qS" if t in SECUR else "w_qU"
            fl = f"({c}${R['q']}={P(qk)})"
            w("e_"+t, f"={b}*{P('w_p_'+t)}*{fl}*(1-{ref('filed')})")
            w("m_"+t, f"={b}*(1-{P('w_p_'+t)}*{fl})*{pay}")
            w("b_"+t, f"=IF({ref('emg')}=1,0,{b}-{ref('e_'+t)}-{ref('m_'+t)}*(1-{ref('filed')}))")
            stop = f"(1-{ref('filed')}*(1-{P('r_ap')}*{ref('inch')}))" if t in ("TLB", "FLN") else f"(1-{ref('filed')})"
            w("i_"+t, f"=({b}-{ref('e_'+t)})*Debt!$E${DR[t]}/4*{stop}")
        w("nN", "=" + "+".join(f"{ref('e_'+t)}*{P('w_x_'+t)}" for t in TK if t in UNS)); w("nX", "=" + "+".join(f"{ref('e_'+t)}*{P('w_x_'+t)}" for t in TK if t in SECUR))
        w("mtot", f"=SUM({ref('m_'+TK[0])}:{ref('m_'+TK[-1])})", b=True)
        w("b_NEW", f"=IF({ref('emg')}=1,0,{p}{R['b_NEW']}+{ref('nN')})"); w("b_EXT", f"=IF({ref('emg')}=1,0,{p}{R['b_EXT']}+{ref('nX')})")
        w("b_DIP", f"=IF({ref('emg')}=1,0,{p}{R['b_DIP']}+{ref('lD')})")
        w("b_EXIT", f"=IF({ref('emg')}=1,MAX(0,{P('r_exl')}*{p}{R['ltme']}-SUM({p}{R['b_JVT']}:{p}{R['b_JVP']}))+{P('r_exrec')}*{p}{R['frec']},{p}{R['b_EXIT']})"); w("b_ABL", f"={ref('abl')}")
        w("i_NEW", f"=({p}{R['b_NEW']}+{ref('nN')})*{P('w_cN')}/4*(1-{ref('filed')})")
        w("i_EXT", f"=({p}{R['b_EXT']}+{ref('nX')})*{P('w_cX')}/4*(1-{ref('filed')}*(1-{P('r_ap')}*{ref('inch')}))")
        w("i_DIP", f"=({p}{R['b_DIP']}+{ref('lD')})*{P('r_dipr')}/4*{ref('inch')}"); w("i_EXIT", f"={ref('b_EXIT')}*{P('r_exr')}/4"); w("i_ABL", f"={p}{R['abl']}*({G['sofr']}+{G['ablsp']})/4")
        w("itot", f"=SUM({ref('i_'+TK[0])}:{ref('i_ABL')})", b=True); w("debt", f"=SUM({ref('b_'+TK[0])}:{ref('b_ABL')})", b=True)
        w("sec", "=" + "+".join(ref("b_"+t) for t in ("TLB","FLN","SLN","NEW","EXT","DIP","EXIT","ABL"))); w("headr", f"={G['seccap']}-{ref('sec')}")
        w("frec", f"={p}{R['frec']}-{ref('cRC')}"); w("fdebt", f"={G['findebt']}*{ref('frec')}"); w("core", f"={ref('debt')}-{ref('fdebt')}")
        nm = lambda num: f'=IF({ref("ltme")}>0,({num})/{ref("ltme")},0)'
        w("glev", nm(ref("core")), X1); w("nlev", nm(f"{ref('core')}-MAX(0,{ref('clc')})"), X1); w("slev", nm(f"{ref('sec')}+{ref('b_JVT')}+{ref('b_JVP')}"), X1)
        if j >= 3:
            w("cov", f"={ref('ltme')}/SUM({l0}{R['itot']}:{ref('itot')})", X2); w("fccr", f"=SUM({l0}{R['fcf']}:{ref('fcf')})/{ref('debt')}", PCT)
    for y in YRS:
        a = ANN[y]
        for key in SUMROWS:
            rg = lambda kk: f"$C{R[kk]}:${LASTC}{R[kk]}"
            f = f"=SUMIF($C${R['yr']}:${LASTC}${R['yr']},{a}${R['yr']},{rg(key)})"
            put(ws, f"{a}{R[key]}", f, N0, b=key in ("rev", "ebitda", "fcf"))
        ec = PC[0] if y == 2026 else PC[4*(y-2026)]
        for key in ENDROWS: put(ws, f"{a}{R[key]}", f"={ec}{R[key]}", ws[f"{ec}{R[key]}"].number_format)
        put(ws, f"{a}{R['aoim']}", f"={a}{R['aoi']}/{a}{R['rev']}", PCT)
        if y > 2026: put(ws, f"{a}{R['gT']}", f"={a}{R['rev']}/{ANN[y-1]}{R['rev']}-1", PCT)
    put(ws, f"B{R['cE']}", "FY26E column = 4Q26 only", i=True)
    ws.column_dimensions["A"].width = 58; ws.column_dimensions["B"].width = 24
    for c in range(3, C0 + NP + 7): ws.column_dimensions[L(c)].width = 10.5
    ws.column_dimensions["C"].width = 11; ws.freeze_panes = f"C{R['q']+1}"
    for key in ("eq", "fcf", "clc", "debt", "itot", "mtot", "rev", "liq"):
        for c in ["A"] + PC: ws[f"{c}{R[key]}"].border = TOP if key != "eq" else Border()
    red = PatternFill("solid", bgColor="F8CBAD")
    ws.conditional_formatting.add(f"G{R['clc']}:{LASTC}{R['clc']}", CellIsRule(operator="lessThan", formula=["0"], fill=red))
    ws.conditional_formatting.add(f"G{R['headr']}:{LASTC}{R['headr']}", CellIsRule(operator="lessThan", formula=["0"], fill=red))
    ws.conditional_formatting.add(f"G{R['status']}:{LASTC}{R['status']}", FormulaRule(formula=[f'OR(G{R["status"]}="GAP",G{R["status"]}="Ch.11")'], fill=red))
    for g0, g1 in ((R["sP"]+1, R["r_adm"]),):
        for rr in range(g0, g1 + 1): ws.row_dimensions[rr].outlineLevel = 1
for k, w_ in enumerate(CW): engine(w_, k)

# ---------------------------------------------------------------- Recovery
ws = RC
title(ws, "Recovery waterfall by case ($mm)", "Claims are set at filing (or at the valuation quarter if there is no filing). Value is set at emergence. Absolute priority, with the IPCo JV assumed to be paid first from the licence it controls.")
header(ws, 4, ["Item"] + CASES)
RW = {}
rec_items = ["name", "fi", "ei", "ci", "vi", "cq", "vq", "_a", "s1", "eb", "mult", "ev", "rcv", "cash", "adm", "dv", "_b", "s2", "kD", "kA", "kJ", "kF", "kS", "kU", "kP", "kG", "kT", "_c",
 "s3", "aD", "aA", "aJ", "net", "enc", "aF", "aS", "sur", "pool", "poolc", "pr", "vF", "vS", "vU", "vP", "res", "vPf", "vEq", "_d", "s4", "pD", "pA", "pJ", "pF", "pS", "pU", "pPf", "pEq", "fulc", "_e", "s5", "xd", "xe", "chk"]
rl = {"name": "Case name", "fi": "Filing index (0 = none)", "ei": "Emergence index (0 = none in horizon)", "ci": "Claims index", "vi": "Valuation index", "cq": "Claims quarter", "vq": "Valuation quarter",
 "s1": "Distributable value", "eb": "LTM EBITDA before valuation quarter", "mult": "Multiple (x)", "ev": "Core enterprise value", "rcv": "Finance receivables at advance rate", "cash": "Cash above minimum operating need", "adm": "Transaction costs", "dv": "Distributable value",
 "s2": "Claims", "kD": "DIP facility", "kA": "ABL", "kJ": "IPCo JV", "kF": "First lien (term loan, 10.25% notes, extended)", "kS": "Second lien (13.50% notes, new exchange notes)", "kU": "Unsecured notes", "kP": "Pension claims", "kG": "Other general unsecured", "kT": "Total claims",
 "s3": "Waterfall", "aD": "Paid to DIP", "aA": "Paid to ABL", "aJ": "Paid to IPCo JV", "net": "Value left for the lien package and below", "enc": "Encumbered value", "aF": "First lien from collateral", "aS": "Second lien from collateral", "sur": "Collateral surplus", "pool": "Unencumbered value plus surplus", "poolc": "Unsecured pool incl. deficiency claims", "pr": "Unsecured pool recovery", "vF": "First lien total", "vS": "Second lien total", "vU": "Unsecured notes total", "vP": "Pension and other unsecured total", "res": "Residual after all debt claims", "vPf": "Preferred", "vEq": "Common",
 "s4": "Recovery (% of claim)", "pD": "DIP", "pA": "ABL", "pJ": "IPCo JV", "pF": "First lien", "pS": "Second lien", "pU": "Unsecured notes", "pPf": "Preferred", "pEq": "Common ($ per share)", "fulc": "Fulcrum class",
 "s5": "Exit capital structure (Chapter 11 cases)", "xd": "Exit debt incl. IPCo JV", "xe": "Value left as new equity", "chk": "Check: value paid equals value available"}
for j, key in enumerate(rec_items):
    r = 5 + j; RW[key] = r
    if key in rl:
        if key in ("s1", "s2", "s3", "s4", "s5"): section(ws, r, rl[key], 16)
        else: put(ws, f"A{r}", rl[key])
def alloc(c):
    z = lambda k: f"{c}{RW[k]}"; put_ = lambda k, f, fmt=N0, b=False: put(RC, z(k), f, fmt, b=b)
    put_("kT", f"=SUM({z('kD')}:{z('kG')})", b=True)
    put_("aD", f"=MIN({z('kD')},MAX(0,{z('dv')}))"); put_("aA", f"=MIN({z('kA')},MAX(0,{z('dv')}-{z('aD')}))"); put_("aJ", f"=MIN({z('kJ')},MAX(0,{z('dv')}-{z('aD')}-{z('aA')}))")
    put_("net", f"=MAX(0,{z('dv')}-{z('aD')}-{z('aA')}-{z('aJ')})"); put_("enc", f"={z('net')}*(1-{UNX[c]})")
    put_("aF", f"=MIN({z('kF')},{z('enc')})"); put_("aS", f"=MIN({z('kS')},{z('enc')}-{z('aF')})"); put_("sur", f"={z('enc')}-{z('aF')}-{z('aS')}")
    put_("pool", f"={z('net')}-{z('enc')}+{z('sur')}"); put_("poolc", f"=({z('kF')}-{z('aF')})+({z('kS')}-{z('aS')})+{z('kU')}+{z('kP')}+{z('kG')}")
    put_("pr", f"=IF({z('poolc')}>0,MIN(1,{z('pool')}/{z('poolc')}),0)", PCT)
    put_("vF", f"={z('aF')}+({z('kF')}-{z('aF')})*{z('pr')}"); put_("vS", f"={z('aS')}+({z('kS')}-{z('aS')})*{z('pr')}"); put_("vU", f"={z('kU')}*{z('pr')}"); put_("vP", f"=({z('kP')}+{z('kG')})*{z('pr')}")
    put_("res", f"=MAX(0,{z('pool')}-{z('poolc')})"); put_("vPf", f"=MIN({G['pref']},{z('res')})"); put_("vEq", f"={z('res')}-{z('vPf')}")
    for a_, b_, k_ in (("pD", "aD", "kD"), ("pA", "aA", "kA"), ("pJ", "aJ", "kJ"), ("pF", "vF", "kF"), ("pS", "vS", "kS"), ("pU", "vU", "kU")):
        put_(a_, f'=IF({z(k_)}>0.5,{z(b_)}/{z(k_)},"n/a")', '0.0%'); RC[z(a_)].alignment = Alignment(horizontal="right")
    put_("pPf", f"={z('vPf')}/{G['pref']}", '0.0%'); put_("pEq", f"={z('vEq')}/{G['sh']}", '$0.00')
    put_("fulc", f'=IF({z("vF")}<{z("kF")}-0.5,"First lien",IF({z("vS")}<{z("kS")}-0.5,"Second lien",IF({z("vU")}<{z("kU")}-0.5,"Unsecured",IF({z("vPf")}<{G["pref"]}-0.5,"Preferred","Common"))))'); RC[z("fulc")].alignment = Alignment(horizontal="right")
    put_("chk", f"=ROUND({z('aD')}+{z('aA')}+{z('aJ')}+{z('vF')}+{z('vS')}+{z('vU')}+{z('vP')}+{z('vPf')}+{z('vEq')}-MAX(0,{z('dv')}),2)", N0)
UNX = {}
for k, cs in enumerate(CASES):
    c = L(2 + k); z = lambda kk: f"{c}{RW[kk]}"; w = lambda kk, f, fmt=N0, b=False: put(ws, z(kk), f, fmt, b=b)
    rng = lambda key: f"{cs}!$G${R[key]}:${LASTC}${R[key]}"; prv = lambda key: f"{cs}!$F${R[key]}:${PC[-2]}${R[key]}"
    prm = lambda key: f"{cs}!$C${R['r_'+key]}"; UNX[c] = prm("unenc")
    w("name", f"=Scenarios!$B${5+k}"); ws[z("name")].alignment = Alignment(wrap_text=True, vertical="top")
    w("fi", f"=IFERROR(MATCH(1,{rng('filed')},0),0)", "0"); w("ei", f"=IFERROR(MATCH(1,{rng('emg')},0),0)", "0")
    dflt = f"MATCH({VQ},{rng('q')},0)"
    w("ci", f"=IF({z('fi')}>0,{z('fi')},{dflt})", "0"); w("vi", f"=IF({z('ei')}>0,{z('ei')},IF({z('fi')}>0,{NP},{dflt}))", "0")
    w("cq", f"=INDEX({rng('q')},{z('ci')})"); w("vq", f"=INDEX({rng('q')},{z('vi')})")
    for kk in ("cq", "vq"): ws[z(kk)].alignment = Alignment(horizontal="right")
    ix = lambda key, i="ci": f"INDEX({prv(key)},{z(i)})"
    w("eb", f"=MAX(0,{ix('ltme','vi')})"); w("mult", f"={prm('mult')}", X2); w("ev", f"={z('eb')}*{z('mult')}"); w("rcv", f"={ix('frec','vi')}*{prm('radv')}")
    w("cash", f"=MAX(0,{ix('clc','vi')}-{G['mincash']})"); w("adm", f"=-{prm('adm')}*({z('ev')}+{z('rcv')})"); w("dv", f"=SUM({z('ev')}:{z('adm')})", b=True)
    w("kD", f"={ix('b_DIP','vi')}"); w("kA", f"={ix('abl')}"); w("kJ", f"={ix('b_JVT','vi')}+{ix('b_JVP','vi')}")
    w("kF", f"={ix('b_TLB')}+{ix('b_FLN')}+{ix('b_EXT')}"); w("kS", f"={ix('b_SLN')}+{ix('b_NEW')}"); w("kU", "=" + "+".join(ix("b_"+t) for t in TK if t in UNS))
    w("kP", f"={prm('pbo')}*{PBO}"); w("kG", f"={prm('guc')}"); alloc(c)
    w("xd", f"=IF({z('ei')}>0,INDEX({rng('b_EXIT')},{z('ei')})+{z('kJ')},0)"); w("xe", f"=IF({z('ei')}>0,MAX(0,{z('dv')}-{z('xd')}),0)")
# multiple sensitivity
put(ws, "I2", "Case shown (1-6):", b=True); put(ws, "J2", 4, "0", "input"); dv6 = DataValidation(type="list", formula1='"1,2,3,4,5,6"'); ws.add_data_validation(dv6); dv6.add("J2")
header(ws, 4, ["Multiple sensitivity for the case selected in J2"] + [""]*7, 9)
for j, m in enumerate((1.0, 1.5, 2.0, 2.5, 3.0, 3.5, 4.0)):
    c = L(10 + j); z = lambda kk: f"{c}{RW[kk]}"; pk = lambda kk: f"=INDEX($B{RW[kk]}:$G{RW[kk]},$J$2)"
    for kk in ("cq", "vq"): put(ws, z(kk), pk(kk)); ws[z(kk)].alignment = Alignment(horizontal="right")
    for kk in ("eb", "rcv", "cash", "kD", "kA", "kJ", "kF", "kS", "kU", "kP", "kG"): put(ws, z(kk), pk(kk), N0)
    put(ws, z("mult"), m, X2, "input"); put(ws, z("ev"), f"={z('eb')}*{z('mult')}", N0)
    put(ws, z("adm"), f"=IF(INDEX($B{RW['ev']}:$G{RW['ev']},$J$2)+{z('rcv')}>0,INDEX($B{RW['adm']}:$G{RW['adm']},$J$2)/(INDEX($B{RW['ev']}:$G{RW['ev']},$J$2)+{z('rcv')})*({z('ev')}+{z('rcv')}),0)", N0)
    put(ws, z("dv"), f"=SUM({z('ev')}:{z('adm')})", N0, b=True); UNX[c] = "INDEX(Restr_Cases!$C$%d:$E$%d,INDEX(Scenarios!$E$5:$E$10,$J$2))" % (X["unenc"], X["unenc"]); alloc(c)
for key in rec_items:
    if key in rl and key[0] != "s" or key == "sur": put(ws, f"I{RW[key]}", rl[key]) if key not in ("name", "fi", "ei", "ci", "vi", "xd", "xe") else None
ws.column_dimensions["A"].width = 50; ws.column_dimensions["I"].width = 46; ws.column_dimensions["H"].width = 3
for c in "BCDEFG": ws.column_dimensions[c].width = 17
for j in range(7): ws.column_dimensions[L(10+j)].width = 11
ws.row_dimensions[5].height = 42; ws.freeze_panes = "B5"

# ---------------------------------------------------------------- Market
ws = MK
title(ws, "What the market is pricing", "Quotes come from different dates and secondary sources. Refresh from TRACE or a dealer run before relying on this tab.")
header(ws, 4, ["Claim", "Principal ($mm)", "Price (% of par)", "Market value ($mm)", "Quote date", "Current yield", "Basis"])
mk = [("ABL", 75, 100, "11/5/26 balance", None, "Assumed at par. Drawn balance per 10-Q"), ("JVT", None, 100, "none", None, "Assumed at par: no quote found"), ("JVP", None, 100, "none", None, "Assumed at par: no quote found"),
 ("TLB", None, 68, "10/29/26", None, "Non-co-op portion marked in the high 60s; co-op portion in the mid 70s (PitchBook via Yahoo Finance)"), ("FLN", None, 65.759, "11/5/26", None, "Bond data site. Bloomberg reported 69 in late October"),
 ("SLN", None, 30.125, "11/5/26", None, "Bond data site"), ("N28", None, 25, "none", None, "ASSUMED: no quote found. The exchange valued them at 75 in new paper"), ("N29", None, 8.15, "12/18/26", None, "Bondfish 8.05 / 8.25. Bloomberg reported 18 in late October"),
 ("N13", None, 12, "none", None, "ASSUMED: no quote found"), ("CVT", None, 8, "none", None, "ASSUMED: no quote found"), ("LEG", None, 9.28, "12/9/26", None, "6.75% 2039 quote applied to both legacy issues (Bond Terminal)")]
for k, (key, p, px, dt, _, src) in enumerate(mk):
    r = 5 + k
    put(ws, f"A{r}", "ABL" if key == "ABL" else f"=Debt!A{DR[key]}")
    put(ws, f"B{r}", p if p else f"=Debt!D{DR[key]}", N0, "input" if p else None); put(ws, f"C{r}", px, '0.0', "input"); put(ws, f"D{r}", f"=B{r}*C{r}/100", N0); put(ws, f"E{r}", dt)
    put(ws, f"F{r}", f"=Debt!E{DR[key]}/(C{r}/100)" if key != "ABL" else None, PCT); put(ws, f"G{r}", src, i=True)
put(ws, "A16", "Debt", b=True); put(ws, "B16", "=SUM(B5:B15)", N0, b=True); put(ws, "D16", "=SUM(D5:D15)", N0, b=True); put(ws, "C16", "=D16/B16*100", '0.0')
put(ws, "A17", "Preferred stock"); put(ws, "B17", f"={G['pref']}", N0); put(ws, "C17", 5, '0.0', "input"); put(ws, "D17", "=B17*C17/100", N0); put(ws, "G17", "ASSUMED. Dividends suspended", i=True)
put(ws, "A18", "Common stock: share price ($)"); put(ws, "C18", 1.25, '$0.00', "input"); put(ws, "D18", f"=C18*{G['sh']}", N0); put(ws, "E18", "12/22/26"); put(ws, "G18", "Google Finance close. The stock moved over 40% in one day that week", i=True)
put(ws, "A19", "Less: unrestricted cash"); put(ws, "D19", f"=-{G['cash0']}", N0)
put(ws, "A20", "Market-implied enterprise value", b=True); put(ws, "D20", "=SUM(D16:D19)", N0, b=True).border = TOP
put(ws, "A21", "Less: finance receivables at 85% of book"); put(ws, "C21", 0.85, PCT, "input"); put(ws, "D21", f"=-C21*{G['finrec0']}", N0)
put(ws, "A22", "Implied value of core business", b=True); put(ws, "D22", "=D20+D21", N0, b=True).border = TOP
put(ws, "A23", "LTM adj. EBITDA, ex tariff refunds (3Q26)"); put(ws, "D23", f"=C2!F{R['ltme']}", N0)
put(ws, "A24", "Implied core multiple", b=True); put(ws, "D24", "=D22/D23", X2, b=True)
put(ws, "A25", "Implied multiple before separating receivables"); put(ws, "D25", "=D20/D23", X2)
for c, w in zip("ABCDEFG", (48, 15, 15, 17, 16, 14, 95)): ws.column_dimensions[c].width = w

# ---------------------------------------------------------------- Historicals
ws = HI
title(ws, "Reported financials ($mm)", "SEC XBRL company facts for Xerox Holdings Corp (CIK 0001770450). Lexmark is included from July 1, 2025.")
header(ws, 4, ["Item", "FY22", "FY23", "FY24", "FY25", "9M25", "9M26", "LTM 3Q26"])
hs = [("Revenue", 7107, 6886, 6221, 7022, 4994, 5636), ("Net income / (loss)", -322, 1, -1321, -1029, -956, -1107), ("Goodwill impairment", 412, 0, 1058, 0, 0, 959), ("D&A", 270, 251, 274, 331, 224, 296),
 ("Interest expense (total)", 199, 198, 225, 334, 234, 331), ("  of which cost of financing", 108, 130, 106, 86, 66, 54), ("Operating cash flow", 159, 686, 511, 224, 16, -77), ("Capex", -36, -29, -27, -37, -21, -39), ("Software", -21, -8, -17, -54, -46, -31),
 ("Decrease in finance receivables", -141, 614, 663, 489, 338, 152), ("Pension and retiree contributions", -124, -102, -145, -161, -123, -118), ("Restructuring payments", -52, -27, -78, -69, -41, -60)]
for k, row in enumerate(hs):
    r = 5 + k; put(ws, f"A{r}", row[0])
    for j, v in enumerate(row[1:]): put(ws, f"{L(2+j)}{r}", v, N0, "input", fill=PatternFill())
    put(ws, f"H{r}", f"=E{r}-F{r}+G{r}", N0)
put(ws, "A18", "Free cash flow", b=True); put(ws, "A19", "Free cash flow before receivable run-off", b=True); put(ws, "A20", "Revenue growth, reported"); put(ws, "A21", "Non-financing interest expense")
for c in "BCDEFGH":
    put(ws, f"{c}18", f"=SUM({c}11:{c}13)", N0, b=True); put(ws, f"{c}19", f"={c}18-{c}14", N0, b=True); put(ws, f"{c}21", f"={c}9-{c}10", N0)
for a_, b_ in ("CB", "DC", "ED", "GF"): put(ws, f"{a_}20", f"={a_}5/{b_}5-1", PCT)
put(ws, "A22", "Cash flow excluding receivable run-off is the figure that matters: since 2024 reported free cash flow has come from shrinking the finance book.", i=True)
header(ws, 24, ["Balance sheet", "12/31/24", "12/31/25", "3/31/26", "6/30/26", "9/30/26"])
bs = [("Cash and equivalents", 576, 512, 585, 495, 412), ("Restricted cash", 55, 53, 52, 57, 118), ("Accounts receivable", 796, 1122, 1218, 1185, 1153), ("Inventories", 695, 1016, 1043, 1043, 1063), ("Accounts payable", 1023, 1498, 1548, 1456, 1484),
 ("Total assets", 8365, 9823, 9902, 9724, 8642), ("Short-term debt", 585, 231, 165, 70, 157), ("Long-term debt", 2814, 4016, 4281, 4153, 4063), ("Total liabilities", 7061, 9150, 9373, 9170, 9095), ("Shareholders' equity", 1076, 444, 299, 323, -683)]
for k, row in enumerate(bs):
    put(ws, f"A{25+k}", row[0])
    for j, v in enumerate(row[1:]): put(ws, f"{L(2+j)}{25+k}", v, N0, "input", fill=PatternFill())
put(ws, "A35", "Total debt (carrying value)", b=True)
for c in "BCDEF": put(ws, f"{c}35", f"={c}31+{c}32", N0, b=True).border = TOP
header(ws, 37, ["Quarterly segment data", "4Q25", "1Q26", "2Q26", "3Q26", "Basis"])
seg = [("Equipment sales", "eq", "Earnings releases. 2Q26 = Print and Other $1,733mm less post-sale $1,346mm"), ("Print post-sale", "ps", "4Q25 = Print and Other $1,873mm less equipment $485mm"), ("IT Solutions, net of eliminations", "its", "Residual to reported revenue"), ("Adj. operating income, ex tariff refunds", "aoi", "2Q26 reported about $204mm less $105mm tariff benefit. 4Q25 = 5.0% margin")]
for k, (n, key, src) in enumerate(seg):
    put(ws, f"A{38+k}", n); put(ws, f"F{38+k}", src, i=True)
    for c, h in zip("BCDE", HC): put(ws, f"{c}{38+k}", f"=C2!{h}{R[key]}", N0)
put(ws, "A42", "Total revenue", b=True); put(ws, "A43", "Reported revenue"); put(ws, "A44", "Difference")
for c, v in zip("BCDE", (2028, 1846, 1922, 1868)): put(ws, f"{c}42", f"=SUM({c}38:{c}40)", N0, b=True); put(ws, f"{c}43", v, N0, "input", fill=PatternFill()); put(ws, f"{c}44", f"={c}42-{c}43", N0)
ws.column_dimensions["A"].width = 46
for c in "BCDEFGH": ws.column_dimensions[c].width = 12

# ---------------------------------------------------------------- Summary
ws = S
title(ws, "Xerox Holdings (XRX): distressed scenario model", "$mm unless stated. Actuals through 9/30/26, pro forma for the 11/13/26 exchange. Every figure on this page is a live formula. Projections are illustrative scenarios, not forecasts.")
header(ws, 4, ["Case"] + CASES); 
def srow(r, n, fn, fmt=N0, b=False):
    put(ws, f"A{r}", n, b=b)
    for k, cs in enumerate(CASES):
        put(ws, f"{L(2+k)}{r}", fn(k, cs), fmt, b=b); ws[f"{L(2+k)}{r}"].alignment = Alignment(horizontal="right", wrap_text=r < 9, vertical="top")
srow(5, "Name", lambda k, c: f"=Scenarios!B{5+k}", b=True); srow(6, "Revenue trajectory", lambda k, c: f"=Scenarios!H{5+k}"); srow(7, "Debt wall strategy", lambda k, c: f"=Scenarios!I{5+k}"); srow(8, "Restructuring path", lambda k, c: f"=Scenarios!J{5+k}")
an = lambda key, y: (lambda k, c: f"={c}!{ANN[y]}{R[key]}")
rg = lambda c, key: f"{c}!$G${R[key]}:${LASTC}${R[key]}"; r28 = lambda c, key: f"{c}!$G${R[key]}:${PC[8]}${R[key]}"
section(ws, 10, "Operations", 7)
srow(11, "Revenue FY26E", an("rev", 2026)); srow(12, "Revenue FY28E", an("rev", 2028)); srow(13, "Revenue CAGR FY26E-FY30E", lambda k, c: f"=({c}!{ANN[2030]}{R['rev']}/{c}!{ANN[2026]}{R['rev']})^(1/4)-1", PCT)
srow(14, "Adj. EBITDA FY26E, ex tariff refunds", an("ltme", 2026)); srow(15, "Adj. EBITDA FY27E", an("ltme", 2027)); srow(16, "Adj. EBITDA FY28E", an("ltme", 2028)); srow(17, "Adj. EBITDA FY30E", an("ltme", 2030))
srow(18, "Free cash flow FY27E", an("fcf", 2027)); srow(19, "Free cash flow FY28E", an("fcf", 2028)); srow(20, "  FY27E before receivable run-off", an("fcfx", 2027))
section(ws, 22, "Debt wall", 7)
srow(23, "Contractual maturities 4Q26-4Q28, net of exchanges", lambda k, c: f"=SUM({r28(c,'mtot')})"); srow(24, "Contractual maturities 2029-2030, net of exchanges", lambda k, c: f"=SUM({rg(c,'mtot')})-SUM({r28(c,'mtot')})")
srow(25, "Liquidity at year-end 2027", an("liq", 2027)); srow(26, "Lowest liquidity through 4Q28", lambda k, c: f"=MIN({r28(c,'liq')})")
srow(27, "First quarter below minimum cash", lambda k, c: f'=IFERROR(INDEX({rg(c,"q")},MATCH(1,{rg(c,"cgap")},0)),"none")')
srow(28, "Peak funding gap through 4Q28", lambda k, c: f"=MAX({r28(c,'gap')})", b=True); srow(29, "Peak funding gap through 4Q30", lambda k, c: f"=MAX({rg(c,'gap')})", b=True)
srow(30, "Core debt / LTM EBITDA, year-end 2027", an("glev", 2027), X1); srow(31, "Core debt / LTM EBITDA, year-end 2028", an("glev", 2028), X1); srow(32, "Lowest headroom to $2.0bn secured debt limit (pre-filing)", lambda k, c: f"=MIN(INDEX({rg(c,'headr')},1):INDEX({rg(c,'headr')},IF(Recovery!{L(2+k)}{RW['fi']}>1,Recovery!{L(2+k)}{RW['fi']}-1,{NP})))")
section(ws, 34, "Restructuring and recovery", 7)
srow(35, "Filing quarter", lambda k, c: f'=IF(Recovery!{L(2+k)}{RW["fi"]}>0,Recovery!{L(2+k)}{RW["cq"]},"none")'); srow(36, "Emergence quarter", lambda k, c: f'=IF(Recovery!{L(2+k)}{RW["ei"]}>0,INDEX({rg(c,"q")},Recovery!{L(2+k)}{RW["ei"]}),"none")')
rv = lambda key: (lambda k, c: f"=Recovery!{L(2+k)}{RW[key]}")
srow(37, "Distributable value", rv("dv")); srow(38, "Total claims", rv("kT"))
for r, (n, key) in zip(range(39, 44), (("IPCo JV recovery", "pJ"), ("First lien recovery", "pF"), ("Second lien recovery", "pS"), ("Unsecured notes recovery", "pU"), ("Preferred recovery", "pPf"))): srow(r, n, rv(key), '0%')
srow(44, "Common ($ per share)", rv("pEq"), '$0.00'); srow(45, "Fulcrum class", rv("fulc"), b=True)
put(ws, "A46", "Recovery in cases with no filing is a hypothetical valuation at the quarter set on Restr_Cases (3Q28).", i=True)
put(ws, "A47", "Model checks"); put(ws, "B47", "=Checks!C4", b=True)
red = PatternFill("solid", bgColor="F8CBAD"); ws.conditional_formatting.add("B28:G29", CellIsRule(operator="greaterThan", formula=["0.5"], fill=red)); ws.conditional_formatting.add("B32:G32", CellIsRule(operator="lessThan", formula=["0"], fill=red))
ws.column_dimensions["A"].width = 56
for c in "BCDEFG": ws.column_dimensions[c].width = 19
for r in (5, 7, 8): ws.row_dimensions[r].height = 42
ws.freeze_panes = "B6"
COL = ["2E75B6", "7F7F7F", "ED7D31", "70AD47", "C00000", "7030A0"]
def lines(anchor, key, ttl, ytitle, fmt):
    ch = LineChart(); ch.title = ttl; ch.height, ch.width = 8.6, 19
    for k, w_ in enumerate(CW):
        s_ = Series(Reference(w_, min_col=C0, max_col=C0+NP-1, min_row=R[key]), title="x"); s_.tx = SeriesLabel(strRef=StrRef(f"Summary!${L(2+k)}$5")); s_.graphicalProperties.line.solidFill = COL[k]; s_.graphicalProperties.line.width = 22000; s_.smooth = False; ch.series.append(s_)
    ch.set_categories(Reference(CW[0], min_col=C0, max_col=C0+NP-1, min_row=R["q"]))
    ch.y_axis.title = ytitle; ch.y_axis.number_format = fmt; ch.x_axis.tickLblPos = "low"
    fix(ch); ws.add_chart(ch, anchor)
def fix(ch):
    ch.roundedCorners = False; ch.legend.position = "b"; ch.legend.overlay = False; ch.title.overlay = False; ch.x_axis.delete = False; ch.y_axis.delete = False
    if ch.y_axis.title: ch.y_axis.title.overlay = False
lines("I4", "clc", "Cash by case (below zero = unfunded)", "$mm", "#,##0")
bc = BarChart(); bc.grouping = "stacked"; bc.overlap = 100; bc.title = "Debt wall, pro forma for November 2026 exchange"; bc.height, bc.width = 8.6, 19
for k in range(4):
    s_ = Series(Reference(DB, min_col=2, max_col=7, min_row=34+k), title=grp[k][0]); s_.graphicalProperties.solidFill = ["A5A5A5", "1F3864", "2E75B6", "ED7D31"][k]; bc.series.append(s_)
bc.set_categories(Reference(DB, min_col=2, max_col=7, min_row=33)); bc.y_axis.title = "$mm"; bc.y_axis.number_format = "#,##0"; fix(bc); ws.add_chart(bc, "I22")
lines("I40", "ltme", "LTM adj. EBITDA by case, ex tariff refunds", "$mm", "#,##0")

# ---------------------------------------------------------------- Checks
ws = CK
title(ws, "Model checks", "Each check returns OK or ERROR."); put(ws, "A4", "Overall", b=True)
header(ws, 6, ["Check", "Value", "Result"]); ck = [("Debt tranches equal reported principal of $4,348mm", f"=Debt!C{TOTR+1}", 0.5), ("Schedule never exceeds tranche balance (count of errors)", f'=COUNTIF(Debt!{CHK}5:{CHK}{4+NT},"ERROR")', 0),
 ("2027 maturities within $5mm of reported ladder", "=Debt!C40", 5), ("2028 maturities within $5mm of reported ladder", "=Debt!D40", 5), ("2029 maturities within $5mm of reported ladder", "=Debt!E40", 5),
 ("Segment revenue equals reported revenue (four quarters)", "=SUMPRODUCT(ABS(Historicals!B44:E44))", 0.5), ("Seasonal working capital sums to zero", f"={G['s1']}+{G['s2']}+{G['s3']}+{G['s4']}", 0.01), ("Core leverage at 3Q26 incl. tariff refunds vs company 5.4x", f"=2924/(C2!F{R['ltme']}+105)-5.4", 0.1)]
for k, cs in enumerate(CASES):
    ck += [(f"{cs}: closing cash = opening + flows over the horizon", f"={cs}!{LASTC}{R['clc']}-{cs}!F{R['clc']}-SUM({cs}!G{R['lF']}:{LASTC}{R['lA']})", 0.5),
           (f"{cs}: debt roll-forward before filing", f"=IF(Recovery!{L(2+k)}{RW['fi']}>0,0,{cs}!{LASTC}{R['debt']}-{cs}!F{R['debt']}-SUM({cs}!G{R['nN']}:{LASTC}{R['nX']})+SUM({cs}!G{R['e_'+TK[0]]}:{LASTC}{R['e_'+TK[-1]]})+SUM({cs}!G{R['mtot']}:{LASTC}{R['mtot']})-SUM({cs}!G{R['lA']}:{LASTC}{R['lA']}))", 0.5),
           (f"{cs}: FY26 free cash flow equals target", f"={cs}!G{R['fcf']}+{G['fcf9m']}-INDEX({RB['fcf26']},{cs}!C{R['oR']},1)", 0.5), (f"{cs}: recovery waterfall fully allocated", f"=Recovery!{L(2+k)}{RW['chk']}", 0.5)]
for k, (n, f, tol) in enumerate(ck):
    r = 7 + k; put(ws, f"A{r}", n); put(ws, f"B{r}", f, '#,##0.00;(#,##0.00);"-"'); put(ws, f"C{r}", f'=IF(ABS(B{r})<={tol},"OK","ERROR")')
put(ws, "C4", f'=IF(COUNTIF(C7:C{6+len(ck)},"OK")={len(ck)},"ALL OK","CHECK ERRORS")', b=True)
ws.column_dimensions["A"].width = 66; ws.column_dimensions["B"].width = 14; ws.column_dimensions["C"].width = 16

# ---------------------------------------------------------------- Sources
ws = SR
title(ws, "Sources, method and limits", "Confidence: High = SEC structured data or two agreeing sources. Medium = search extract of a filing or deck. Low = single secondary source.")
header(ws, 4, ["Data", "Source", "Confidence", "Link"])
E10 = "https://www.sec.gov/Archives/edgar/data/1770450/000177045026000051/xrx-20260930.htm"
src = [("Income statement, cash flow, balance sheet", "SEC XBRL company facts API, 10-Q for 9/30/26 and prior filings", "High", "https://data.sec.gov/api/xbrl/companyfacts/CIK0001770450.json"),
 ("Total principal $4,348mm; $450mm JV debt; $1,296mm finance-asset debt; ABL terms", "10-Q for 9/30/26 (search extract)", "Medium", E10), ("Issuer-level debt at 6/30/26 and FY25 ladder", "10-Q for 6/30/26 and FY25 10-K (search extracts)", "Medium", "https://www.sec.gov/Archives/edgar/data/1770450/000177045026000009/xrx-20251231.htm"),
 ("Tranche balances", "3Q26 earnings presentation (search extract; convertible $392mm, term loan $705mm, 2029 notes $500mm)", "Medium", "https://iprsoftwaremedia.com/84/files/20269/45d92c20de938fac321d97629783cecc/3Q2026-XRX-Presentation.pdf"),
 ("Second lien $494mm; JV term loan pricing S+812.5", "2Q26 and 1Q26 decks; Octus", "Medium", "https://octus.com/resources/articles/xerox-lenders-prepare-to-enter-into-co-op-agreement-following-deal-away/"),
 ("2028 ($752mm) and 2029 ($1,137mm) maturities before the exchange", "MetaTrader summary of the 10-Q", "Low", "https://www.metatrader.com/en/symbols/nasdaq/xrx/documents/3161690-quarterly-report-q3-fy2026"),
 ("November 2026 exchange: $121.086mm new first lien notes, 3.872mm shares", "8-K 11/13/26", "Medium", "https://www.sec.gov/Archives/edgar/data/1770450/000119312526460692/d134827d8k.htm"),
 ("FY26 guidance, 3Q26 segments, leverage 5.4x / 4.7x", "3Q26 earnings release and call", "Medium", "https://www.nasdaq.com/press-release/xerox-releases-third-quarter-results-2026-10-29"),
 ("$105mm tariff benefit in 2Q26; $80mm claim sale", "2Q26 earnings release", "Medium", "https://www.nasdaq.com/press-release/xerox-releases-second-quarter-results-2026-07-30"),
 ("Pension $1,068mm and retiree $159mm", "FY25 10-K (search extract)", "Medium", "https://www.sec.gov/Archives/edgar/data/1770450/000177045026000009/xrx-20251231.htm"),
 ("Term loan marks", "PitchBook via Yahoo Finance", "Low", "https://finance.yahoo.com/markets/stocks/articles/xerox-debt-tumbles-q3-loss-162856916.html"), ("8.875% 2029 quote", "Bondfish", "Low", "https://bondfish.com/en/bonds/USU98401AE97"), ("6.75% 2039 quote", "Bond Terminal", "Low", "https://bondterminal.com/calculator/US984121CB79")]
for k, row in enumerate(src):
    for c, v in zip("ABCD", row): put(ws, f"{c}{5+k}", v, wrap=c in "AB")
r = 6 + len(src); section(ws, r, "Known simplifications", 4)
lim = ["Credit model, not a three-statement model: there is no projected balance sheet or GAAP net income.",
 "Interest is computed on opening balances and paid quarterly. Actual notes pay semi-annually.",
 "Unsecured notes are one class. Guarantee differences between the Holdings notes and the legacy Corp 2035 / 2039 notes are not modelled and could move value between them.",
 "New exchange notes are ranked with the second lien. The November 2026 exchange issued first lien notes, which would dilute first lien recoveries instead.",
 "The IPCo JV is assumed to ride through Chapter 11 in full because it controls the brand licence. A challenge to the February 2026 transfer is not modelled.",
 "Cases without a filing let cash go negative to size the gap. No interest is charged on the gap.",
 "Stock warrants ($8.00 strike) and convertible conversion are ignored as far out of the money.",
 "Restricted cash of $118mm is excluded from liquidity.",
 "Exchange gains, cancellation-of-debt tax and NOL limits are not modelled."]
for k, t in enumerate(lim): put(ws, f"A{r+1+k}", t)
for c, w in zip("ABCD", (62, 62, 12, 100)): ws.column_dimensions[c].width = w

# ---------------------------------------------------------------- Sensitivity (filled by run_sensitivity.py)
ws = SN
title(ws, "Sensitivity to organic growth (static)", "Pasted results from run_sensitivity.py, not live. Re-run after changing inputs.")
import json, os
fn = os.path.join(os.path.dirname(os.path.abspath(__file__)), "sensitivity.json")
if os.path.exists(fn):
    d = json.load(open(fn)); r = 4
    for blk in d["blocks"]:
        put(ws, f"A{r}", blk["title"], b=True); header(ws, r+1, ["Growth overlay on managed decline (pp per year, 2027 on)"] + blk["overlay"])
        for j in range(len(blk["overlay"])): ws.cell(r+1, 2+j).number_format = '+0.0%;-0.0%;0.0%'
        for i_, (n, vals, f) in enumerate(blk["rows"]):
            put(ws, f"A{r+2+i_}", n)
            for j, v in enumerate(vals): put(ws, f"{L(2+j)}{r+2+i_}", v, f); ws.cell(r+2+i_, 2+j).alignment = Alignment(horizontal="right")
        r += len(blk["rows"]) + 4
ws.column_dimensions["A"].width = 58
for c in "BCDEFGH": ws.column_dimensions[c].width = 12

for w_ in wb.worksheets:
    w_.page_setup.orientation = "landscape"; w_.page_setup.fitToWidth = 1; w_.page_setup.fitToHeight = 0; w_.sheet_properties.pageSetUpPr.fitToPage = True
for w_, col in ((S, NAVY), (SC, "FFC000"), (RV, "FFC000"), (WL, "FFC000"), (RS, "FFC000"), (RC, NAVY)): w_.sheet_properties.tabColor = col
wb.save(OUT)
