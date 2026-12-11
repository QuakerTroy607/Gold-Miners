import type { CompanyInputs } from '../../types';

// Talisker Resources Ltd. (TSX: TSK, OTCQX: TSKFF): Bralorne Gold Project, British Columbia.
//
// Compiled Dec 11, 2026 from public company releases and press coverage:
//  - FY2025 MD&A (Mar 31, 2026): 2,445 oz produced in 2025, the first year of production. First
//    gold sale was in Aug 2025, from ore toll-milled at Nicola Mining's Craigmont mill in Merritt, BC.
//  - 2026 operational update (Sep 14, 2026): ~4,884 oz produced to Aug 31, 2026 from 19,014 t at
//    7.99 g/t. BK-9870 stoping started late Q3, ventilation upgrades were commissioned in October,
//    and direct-ship ore sales to Taiwan (via Ocean Partners) began in Aug 2026. The 750 tpd permit
//    amendment was resubmitted in Jul 2026, with a decision expected around Jan 2027.
//  - Bralorne PEA (Sep 21, 2026): ~110 koz/yr average over a 14-yr life from mill commissioning
//    (17.6 yrs including ramp-up). Pre-expansion AISC is US$2,957/oz, LOM AISC US$1,914/oz and
//    post-expansion AISC US$1,782/oz. Initial capex is C$416M and sustaining capex C$782M. After-tax
//    NPV5 is C$1,048M with a 31.3% IRR at US$3,500/oz gold. The study relies substantially on Inferred
//    resources. A third-party read of the PEA gives a pre-mill ramp of ~25 koz (2027), ~50 koz (2028)
//    and ~60 koz (2029), with mill start-up around late 2030 to early 2031.
//  - 2026 MRE (effective Dec 31, 2025): M&I is 206,300 oz at 8.91 g/t; Inferred is 3,151,000 oz at
//    8.73 g/t; both use a 2.3 g/t cut-off and US$3,200/oz gold.
//  - Capital structure (Aug 2026): 206.94M basic shares, 39.86M warrants, 4.07M options and 3.32M
//    RSUs, for 254.18M all-in FD. At Jan 12, 2026 it was 177.6M shares, 26.7M warrants and 8.9M
//    options/RSUs, or 213.2M FD.
//
// ESTIMATES are flagged inline. In particular, 2025/2026 AISC is not company-reported, because
// Talisker is not yet in commercial production. Verify against SEDAR+ filings before relying on
// any of this.

const FX_NOW = 1.42; // C$ per US$1, Dec 2026 (~1.40–1.42 through Q4 2026)

export const talisker: CompanyInputs = {
  id: 'tsk',
  name: 'Talisker Resources Ltd.',
  ticker: 'TSK',
  shares: {
    basicSharesOutstanding: 206_936_576,
    restrictedShareUnits: 3_320_005,
    options: [
      // Strikes are in C$. All are out of the money at C$0.55, so the treasury method adds nothing.
      { count: 4_071_500, strikePrice: 0.8 }, // stock options: ESTIMATED wtd-avg strike
      { count: 13_624_999, strikePrice: 2.7 }, // TSK.WT.A, from the Mar 2026 C$2.00 unit deal; expire Mar 10, 2028
      { count: 26_230_427, strikePrice: 1.1 }, // other warrants: ESTIMATED wtd-avg strike
    ],
    convertibleNotes: [],
  },
  balanceSheet: {
    cashAndEquivalents: 30_600_000, // ~C$43.5M, latest reported 2026 balance, at 1.42
    totalDebt: 2_800_000, // ~C$4M of loans and leases; the C$11M equipment facility is largely undrawn
    streamingObligations: 0,
  },
  market: {
    sharePrice: 0.55, // C$, TSX close Dec 10, 2026 (52-wk range C$0.51–2.35)
    asOfDate: '2026-12-10',
    currency: 'CAD',
    fxPerUsd: FX_NOW,
  },
  reserves: {
    provenProbableReservesOz: 0,
    measuredIndicatedResourcesOz: 206_300,
    inferredResourcesOz: 3_151_000,
    reserveGoldPriceAssumption: 3200, // resource (not reserve) price: no reserves have been declared
    commentary:
      'No mineral reserves: the production decision at Bralorne is not based on a feasibility study, and the Sep 2026 PEA leans heavily on 3.15 Moz of Inferred resources (8.73 g/t). M&I is only 206 koz, so "resource life" on M&I alone understates the system. The 2026 resource conversion drilling (30.9 km, 121 holes at Mustang/Bralorne West) has to keep converting Inferred to M&I ahead of the mine plan. High-grade, narrow-vein orogenic system along the historic Bralorne–Pioneer camp (~4 Moz past production); land package expanded to ~24,000 ha (40 km of strike) in Jul 2026.',
  },
  projections: [
    // 2025A production. AISC ESTIMATED (pre-commercial ramp-up, fixed costs over ~2.4 koz).
    { year: 2025, productionOz: 2_445, aiscPerOz: 4_200, growthCapex: 20_000_000, otherCashCosts: 12_000_000, taxRatePct: 0 },
    // 2026E: 4,884 oz to Aug 31 plus ~900 oz/month Sep–Dec (stoping, vent upgrade, DSO to Taiwan).
    { year: 2026, productionOz: 8_500, aiscPerOz: 3_400, growthCapex: 25_000_000, otherCashCosts: 14_000_000, taxRatePct: 0 },
    // 2027–2029: PEA pre-mill ramp (ore sorting plant + 750 tpd permit) at PEA pre-expansion AISC.
    { year: 2027, productionOz: 25_000, aiscPerOz: 2_957, growthCapex: 25_000_000, otherCashCosts: 10_000_000, taxRatePct: 2 },
    { year: 2028, productionOz: 50_000, aiscPerOz: 2_957, growthCapex: 70_000_000, otherCashCosts: 10_000_000, taxRatePct: 2 },
    { year: 2029, productionOz: 60_000, aiscPerOz: 2_957, growthCapex: 105_000_000, otherCashCosts: 10_000_000, taxRatePct: 2 },
    // 2030: last pre-mill year / mill commissioning (blended AISC).
    { year: 2030, productionOz: 70_000, aiscPerOz: 2_600, growthCapex: 80_000_000, otherCashCosts: 10_000_000, taxRatePct: 2 },
    // 2031+: mill ramp-up then post-expansion steady state (PEA post-expansion AISC US$1,782/oz).
    { year: 2031, productionOz: 105_000, aiscPerOz: 1_850, growthCapex: 13_000_000, otherCashCosts: 10_000_000, taxRatePct: 2 },
    { year: 2032, productionOz: 120_000, aiscPerOz: 1_782, growthCapex: 0, otherCashCosts: 10_000_000, taxRatePct: 10 },
    { year: 2033, productionOz: 120_000, aiscPerOz: 1_782, growthCapex: 0, otherCashCosts: 10_000_000, taxRatePct: 25 },
  ],
  capitalAllocation: {
    // Long-run effective rate once tax pools are used up: 13% BC net revenue mineral tax plus
    // 27% federal + BC income tax on the remainder (mineral tax is deductible) = 36.5%.
    effectiveTaxRatePct: 36.5,
    dividendPerShare: 0,
    buybackPayoutOfResidualFcfPct: 0,
    minCashBuffer: 10_000_000,
  },
  // 2025 uses the ~year-end close (C$1.36 on Dec 17, 2025) and the Jan 12, 2026 FD count. 2026 uses
  // the Dec 10, 2026 close and the latest reported (Aug 2026) FD count. Estimate years hold today's
  // C$0.55 ("yield to a buyer today") and roll FD shares forward through the equity needed to fund
  // the C$416M mill build.
  capitalMarkets: [
    { year: 2025, isActual: true, sharePrice: 1.36, fxPerUsd: 1.37, fdSharesOverride: 213_200_000, equityRaised: 0, otherDilutionShares: 0 },
    { year: 2026, sharePrice: 0.55, fxPerUsd: FX_NOW, fdSharesOverride: 254_183_507, equityRaised: 0, otherDilutionShares: 0 },
    // ESTIMATED funding: C$100M of equity alongside cash on hand, pre-mill operating margin and
    // roughly US$75M of project debt or stream (not modeled here) to fund the US$293M initial capex.
    { year: 2027, sharePrice: 0.55, fxPerUsd: FX_NOW, equityRaised: 25_000_000, otherDilutionShares: 3_000_000 },
    // 2028: construction-decision equity, plus SBC, less the 13.62M C$2.70 TSK.WT.A expiring OTM.
    { year: 2028, sharePrice: 0.55, fxPerUsd: FX_NOW, equityRaised: 75_000_000, otherDilutionShares: 3_000_000 - 13_624_999 },
    { year: 2029, sharePrice: 0.55, fxPerUsd: FX_NOW, equityRaised: 0, otherDilutionShares: 3_000_000 },
    { year: 2030, sharePrice: 0.55, fxPerUsd: FX_NOW, equityRaised: 0, otherDilutionShares: 3_000_000 },
    { year: 2031, sharePrice: 0.55, fxPerUsd: FX_NOW, equityRaised: 0, otherDilutionShares: 3_000_000 },
    { year: 2032, sharePrice: 0.55, fxPerUsd: FX_NOW, equityRaised: 0, otherDilutionShares: 3_000_000 },
    { year: 2033, sharePrice: 0.55, fxPerUsd: FX_NOW, equityRaised: 0, otherDilutionShares: 3_000_000 },
  ],
  equityIssuance: {
    issueDiscountPct: 10,
    warrantCoveragePct: 50, // matches the half-warrant units of the Mar 2026 financing
  },
  notes:
    'Single-asset junior producer in transition: ~8.5 koz in 2026 from DSO and toll milling, ramping toward ~110 koz/yr only after a C$416M mill build (PEA, Sep 2026). Average corporate tax rate is an effective cash rate: ~0% while loss-making with exploration pools, then the 2% BC net-current-proceeds mineral tax during the build while the capex shelters income tax, rising toward 36.5% (13% BC net revenue tax plus 27% federal/BC income tax) once the pools are used up. AISM is before growth capex, exploration outside AISC and financing, so the high out-year AISM yields assume the mill gets built and financed on these terms. At C$0.55, down from a C$2.35 52-week high, the market is pricing in serious execution, dilution and Inferred-resource risk, against a backdrop of gold down ~16% YTD, a Dec 2026 Fed hike and a strong US$.',
};
