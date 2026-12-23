# Xerox (XRX) distressed scenario model

`xerox_distressed_model.xlsx` is a quarterly credit model (4Q26 to 4Q30) with live formulas. Six cases calculate side by side.
Each case combines one option from three independent axes, set on the `Scenarios` tab:

| Axis | Options | Tab |
|---|---|---|
| Organic revenue | Stabilisation, managed decline, accelerated decline | `Rev_Cases` |
| Debt wall | Run to maturity, amend and extend at par, discounted uptier | `Wall_Cases` |
| Restructuring | None, prearranged Chapter 11, free-fall Chapter 11 | `Restr_Cases` |

`C1` to `C6` hold the engine, `Recovery` the waterfall, `Market` the value implied by quoted prices, and `Sources` the provenance and limits.
Yellow cells with blue text are inputs. Projections are illustrative scenarios, not forecasts or investment advice.

## Rebuild

`build_model.py` regenerates the workbook and **overwrites edits made in Excel**. The `Sensitivity` tab is static.

```bash
python3 build_model.py && python3 run_sensitivity.py && python3 build_model.py
```

Needs `openpyxl` and LibreOffice (`soffice`). Open the file in Excel or LibreOffice afterwards to calculate values.
