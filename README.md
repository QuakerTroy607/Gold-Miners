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

Three example companies are preloaded (Newmont, Agnico Eagle, Barrick) in
[`src/data/companies/`](src/data/companies/), plus a shared gold price deck
in [`src/data/goldPrice.ts`](src/data/goldPrice.ts).

**These figures are illustrative placeholders for demonstration only** —
not pulled live from filings. Before using this for real analysis, either:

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
- **Cash taxes** are a flat effective rate applied to positive pretax cash
  flow; no NOLs, minimum taxes, or per-jurisdiction detail.
- Convertible notes are treated as dilutive (if-converted) whenever
  in-the-money; if not, they're assumed repaid in cash without adjusting
  enterprise value logic beyond total debt.

## Stack

Vite + React + TypeScript + Tailwind CSS v4 + Recharts. No backend — all
computation runs client-side from the in-memory data model.
