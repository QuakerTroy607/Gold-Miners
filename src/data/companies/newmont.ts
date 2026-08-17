import type { CompanyInputs } from '../../types';

// ILLUSTRATIVE PLACEHOLDER DATA. Approximate ballpark figures only — replace
// with actuals from the company's most recent 10-K, investor presentation,
// and reserve/resource statement before using this for real decisions.
export const newmont: CompanyInputs = {
  id: 'nem',
  name: 'Newmont Corporation',
  ticker: 'NEM',
  shares: {
    basicSharesOutstanding: 1_140_000_000,
    restrictedShareUnits: 6_000_000,
    options: [{ count: 2_000_000, strikePrice: 45 }],
    convertibleNotes: [],
  },
  balanceSheet: {
    cashAndEquivalents: 3_000_000_000,
    totalDebt: 8_400_000_000,
    streamingObligations: 0,
  },
  market: {
    sharePrice: 55,
    asOfDate: '2026-08-17',
  },
  reserves: {
    provenProbableReservesOz: 128_000_000,
    measuredIndicatedResourcesOz: 150_000_000,
    inferredResourcesOz: 50_000_000,
    reserveGoldPriceAssumption: 1400,
    commentary:
      'Largest reserve base among senior gold producers post-Newcrest acquisition. Reserve replacement has historically kept pace with depletion via exploration and the Newcrest tier-1 assets (Cadia, Lihir, Brucejack), but reserve life is only average for the sector given the scale of annual production. Portfolio simplification (non-core asset divestitures announced 2023-24) should modestly improve capital intensity per ounce over time.',
  },
  projections: [
    { year: 2026, productionOz: 5_900_000, aiscPerOz: 1450, growthCapex: 900_000_000, otherCashCosts: 400_000_000 },
    { year: 2027, productionOz: 6_000_000, aiscPerOz: 1490, growthCapex: 800_000_000, otherCashCosts: 410_000_000 },
    { year: 2028, productionOz: 5_950_000, aiscPerOz: 1530, growthCapex: 700_000_000, otherCashCosts: 420_000_000 },
    { year: 2029, productionOz: 5_800_000, aiscPerOz: 1570, growthCapex: 650_000_000, otherCashCosts: 430_000_000 },
    { year: 2030, productionOz: 5_700_000, aiscPerOz: 1610, growthCapex: 600_000_000, otherCashCosts: 440_000_000 },
  ],
  capitalAllocation: {
    effectiveTaxRatePct: 32,
    dividendPerShare: 1.0,
    buybackPayoutOfResidualFcfPct: 60,
    minCashBuffer: 2_000_000_000,
  },
  notes:
    'Post-Newcrest integration story: synergy capture and non-core divestitures are the key swing factors for FCF over 2026-2028. Largest-cap, most liquid name in the sector — often trades at a premium multiple as the sector bellwether.',
};
