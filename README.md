# Gold Miners Valuation Tool

An interactive valuation model for public gold mining companies. For each
company it computes:

- **Fully diluted share count** — basic shares + RSUs/PSUs + net dilution
  from in-the-money options (treasury stock method) + in-the-money
  convertible notes (if-converted method).
- **Gold price projections** — an editable bear/base/bull deck (USD/oz),
  shared across all companies, driving every downstream number.
- **AISC projections** — per-year all-in sustaining cost guidance, editable
  alongside production.
- **Reserve life & resource life** — proven & probable reserves and
  measured & indicated resources divided by near-term run-rate production,
  plus free-text commentary per company (jurisdiction mix, reserve
  replacement track record, growth optionality, etc).
- **FCF yield & FCF per share** — projected free cash flow (revenue − AISC
  cash costs − other cash costs − growth capex − cash taxes) per scenario,
  per year, expressed as a yield on today's market cap and on a per-share
  basis.
- **AISM model** — per-year estimated production, AISC/oz, AISM
  (all-in sustaining margin, US$M), AISM yield on fully diluted market cap,
  share price, fully diluted shares, FD market cap and average corporate tax
  rate (plus after-tax AISM and yield), by gold price scenario, with CSV
  export.
- **Expected share buybacks** — a capital allocation model that pays a
  fixed dividend, then allocates a configurable share of *residual* FCF to
  buybacks (subject to a minimum cash buffer), and tracks the resulting
  decline in fully diluted shares outstanding over the projection period.

## Running it

```bash
npm install
npm run dev
```

Then open the printed local URL. `npm run build` produces a static
production build in `dist/`.

## Data model & editing

Four companies are preloaded in [`src/data/companies/`](src/data/companies/),
plus a shared 2025–2033 gold price deck in
[`src/data/goldPrice.ts`](src/data/goldPrice.ts) (2025 = LBMA average,
2026 = near-complete-year estimate, 2027+ = bear/base/bull assumptions).

- **Talisker Resources (TSK)** — a 2025–2033 model of the Bralorne Gold
  Project built from company releases and filings as of Dec 2026 (FY2025
  MD&A, the Sep 2026 operational update and PEA, the 2026 resource
  statement, and the reported capital structure). Estimates, such as AISC
  before commercial production, the funding plan for the mill and the tax
  schedule, are flagged inline in
  [`talisker.ts`](src/data/companies/talisker.ts).
- **Newmont, Agnico Eagle, Barrick** — **illustrative placeholders only**,
  not pulled from filings.

Before using any of this for real analysis, either:

1. Edit the numbers directly in the app (share price, share count, balance
   sheet, capital allocation policy, production/AISC guidance, reserves,
   commentary, and the gold price deck are all editable in place — see
   the banner in the app for a reminder), or
2. Edit the source `.ts` files in `src/data/companies/` with figures from
   each company's most recent 10-K / 40-F / AIF, investor presentation,
   and reserve & resource statement, or
3. Add a new company by copying an existing file in
   `src/data/companies/` and registering it in
   `src/data/companies/index.ts`.

Edits made in the running app are session-only (kept in React state, one
snapshot per company) — use "Reset edits" to revert to the source data, or
edit the source files directly for changes you want to persist.

## Model mechanics & simplifications

The valuation engine lives in [`src/lib/valuation.ts`](src/lib/valuation.ts).
Key simplifications worth knowing about:

- **Buybacks execute at today's share price** for every projected year —
  real repurchase prices move with the (unforecast) share price path, so
  this is a simplification, not a share-price forecast.
- **FCF yield** is always computed against today's market cap (not a
  projected future market cap), consistent with "yield to a buyer today."
- **Reserve/resource life** uses the average of the first three projection
  years' production as the run-rate denominator.
- **Cash taxes** use each year's average corporate tax rate when one is set
  (Projections or AISM panel), else the flat default rate. NOLs, minimum
  taxes and per-jurisdiction detail aren't modeled beyond what you put in
  that per-year rate.
- **Listing currency** — share price, option/warrant strikes and dividends
  per share are in the listing currency (e.g. C$ for TSX names) and
  converted at the FX rate (listing currency per US$1). All other money
  fields are US$.
- **AISM model** — AISM = (gold price − AISC) × production, so it's before
  growth capex, exploration outside AISC, interest and tax. AISM yield is
  measured against each year's FD market cap, where FD is the *all-in*
  count (every option, warrant, RSU and convertible, no treasury-method
  netting, the usual convention for juniors). The summary cards and FCF
  model still use treasury-method FD. Estimate years use your per-year
  share price (default: today's price held flat, i.e. "yield to a buyer
  today"). FD shares roll forward as
  `prior FD + equity raised ÷ (price × (1 − discount)) × (1 + warrant
  coverage) + other dilution`, unless a reported count is set for that
  year. Companies without explicit capital markets data default to a flat
  price and no dilution.
- Convertible notes are treated as dilutive (if-converted) whenever
  in-the-money; if not, they're assumed repaid in cash without adjusting
  enterprise value logic beyond total debt.

## Stack

Vite + React + TypeScript + Tailwind CSS v4 + Recharts. No backend — all
computation runs client-side from the in-memory data model.

## Excel AISM models

[`models/`](models/) holds standalone Excel versions of the AISM model
(2025–2033, live formulas, bear/base/bull selector) for Talisker Resources,
Endeavour Mining, Aris Mining and Mineros, plus
`Gold_Miners_AISM_Comparison_2025-2033.xlsx`, which holds all four models in
one workbook behind a live Comparison sheet (one gold-scenario selector
drives every model). Each company's inputs, sources
and flagged estimates live in
[`models/build_aism_models.py`](models/build_aism_models.py), which
regenerates every workbook from the shared template in
[`models/aism_template.py`](models/aism_template.py):

```bash
python models/build_aism_models.py
```

openpyxl writes formulas without cached values, so open the files in Excel
(or recalculate them with LibreOffice) before reading them with other tools.
