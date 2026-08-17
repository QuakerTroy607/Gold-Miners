import type { CompanyInputs } from '../../types';

// ILLUSTRATIVE PLACEHOLDER DATA. Approximate ballpark figures only — replace
// with actuals from the company's most recent 10-K, investor presentation,
// and reserve/resource statement before using this for real decisions.
export const barrick: CompanyInputs = {
  id: 'gold',
  name: 'Barrick Mining Corporation',
  ticker: 'GOLD',
  shares: {
    basicSharesOutstanding: 1_780_000_000,
    restrictedShareUnits: 6_500_000,
    options: [{ count: 3_000_000, strikePrice: 17 }],
    convertibleNotes: [],
  },
  balanceSheet: {
    cashAndEquivalents: 4_000_000_000,
    totalDebt: 4_900_000_000,
    streamingObligations: 0,
  },
  market: {
    sharePrice: 19,
    asOfDate: '2026-08-17',
  },
  reserves: {
    provenProbableReservesOz: 77_000_000,
    measuredIndicatedResourcesOz: 130_000_000,
    inferredResourcesOz: 40_000_000,
    reserveGoldPriceAssumption: 1300,
    commentary:
      'Reserve base is heavily weighted to Nevada Gold Mines (JV with Newmont) and Loulo-Gounkoto in Mali, alongside the large but capital-intensive Reko Diq and Fourmile growth projects. Mali operations carry elevated political and fiscal risk (2024-25 disputes with the Malian government); jurisdictional mix is more diverse but also riskier than Agnico Eagle. Reko Diq and Fourmile represent meaningful multi-decade reserve life extension optionality once developed, but require large up-front capex before contributing production.',
  },
  projections: [
    { year: 2026, productionOz: 3_900_000, aiscPerOz: 1380, growthCapex: 1_400_000_000, otherCashCosts: 380_000_000 },
    { year: 2027, productionOz: 3_950_000, aiscPerOz: 1420, growthCapex: 1_600_000_000, otherCashCosts: 390_000_000 },
    { year: 2028, productionOz: 4_000_000, aiscPerOz: 1450, growthCapex: 1_500_000_000, otherCashCosts: 400_000_000 },
    { year: 2029, productionOz: 4_100_000, aiscPerOz: 1480, growthCapex: 1_200_000_000, otherCashCosts: 410_000_000 },
    { year: 2030, productionOz: 4_200_000, aiscPerOz: 1510, growthCapex: 900_000_000, otherCashCosts: 420_000_000 },
  ],
  capitalAllocation: {
    effectiveTaxRatePct: 36,
    dividendPerShare: 0.44,
    buybackPayoutOfResidualFcfPct: 40,
    minCashBuffer: 3_000_000_000,
  },
  notes:
    'Heavy near-term growth capex (Reko Diq, Fourmile, Lumwana expansion) weighs on FCF and buyback capacity through the late-2020s despite a large reserve/resource base. Mali fiscal/political risk is a company-specific overhang worth tracking closely; watch for resolution or further escalation.',
};
