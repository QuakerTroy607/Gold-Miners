"""Re-runs the workbook with growth overlays on the managed decline case and saves sensitivity.json.
Usage: python3 build_model.py && python3 run_sensitivity.py && python3 build_model.py (then recalculate in Excel or LibreOffice)"""
import json, os, subprocess, tempfile
from concurrent.futures import ThreadPoolExecutor
from openpyxl import load_workbook
HERE = os.path.dirname(os.path.abspath(__file__)); SRC = os.path.join(HERE, "xerox_distressed_model.xlsx")
OV = [-0.03, -0.015, 0.0, 0.015, 0.03, 0.045]
N0 = '#,##0;(#,##0);"-"'
ROWS = [("Adj. EBITDA FY28E ($mm)", 16, N0), ("Free cash flow FY28E ($mm)", 19, N0), ("Lowest liquidity through 4Q28 ($mm)", 26, N0),
        ("Peak funding gap through 4Q28 ($mm)", 28, N0), ("Peak funding gap through 4Q30 ($mm)", 29, N0), ("First quarter below minimum cash", 27, "@")]
WALLS = ((1, "Run to maturity, no market access"), (3, "Discounted uptier exchange"), (2, "Amend and extend at par"))
def run(arg):
    wall, name = arg
    wb = load_workbook(SRC); ws = wb["Scenarios"]
    for k, o in enumerate(OV):
        for col, v in zip("CDEFG", (2, wall, 1, o, None)): ws[f"{col}{5+k}"].value = v
    with tempfile.TemporaryDirectory() as d:
        p = os.path.join(d, "s.xlsx"); wb.save(p); out = os.path.join(d, "out")
        subprocess.run(["soffice", "--headless", f"-env:UserInstallation=file://{d}/prof", "--convert-to", "xlsx", "--outdir", out, p], check=True, capture_output=True, timeout=120)
        r = load_workbook(os.path.join(out, "s.xlsx"), data_only=True)["Summary"]
        assert r["B47"].value == "ALL OK", r["B47"].value
        return {"title": f"Managed decline, no filing. Debt wall strategy: {name}", "overlay": OV, "rows": [(n, [r.cell(rr, 2 + k).value for k in range(len(OV))], f) for n, rr, f in ROWS]}
with ThreadPoolExecutor(3) as ex: blocks = list(ex.map(run, WALLS))
json.dump({"blocks": blocks}, open(os.path.join(HERE, "sensitivity.json"), "w"), indent=1)
