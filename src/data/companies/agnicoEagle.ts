import type { CompanyInputs } from '../../types';

// ILLUSTRATIVE PLACEHOLDER DATA. Approximate ballpark figures only — replace
// with actuals from the company's most recent 10-K/AIF, investor
// presentation, and reserve/resource statement before using this for real
// decisions.
export const agnicoEagle: CompanyInputs = {
  id: 'aem',
  name: 'Agnico Eagle Mines Limited',
  ticker: 'AEM',
  shares: {
    basicSharesOutstanding: 483_000_000,
    restrictedShareUnits: 1_200_000,
    options: [{ count: 1_800_000, strikePrice: 60 }],
    convertibleNotes: [],
  },
  balanceSheet: {
    cashAndEquivalents: 1_000_000_000,
    totalDebt: 1_100_000_000,
    streamingObligations: 0,
  },
  market: {
    sharePrice: 95,
    asOfDate: '2026-08-17',
  },
  reserves: {
    provenProbableReservesOz: 53_000_000,
    measuredIndicatedResourcesOz: 75_000_000,
    inferredResourcesOz: 25_000_000,
    reserveGoldPriceAssumption: 1300,
    commentary:
      'Consistently one of the best reserve-replacement track records in the sector, anchored by low-cost, long-life Canadian assets (Malartic, Detour, LaRonde complex) plus Fosterville and Nunavut operations. Concentration in stable, tier-1 mining jurisdictions (Canada, Australia, Finland, Mexico) supports a premium valuation multiple versus peers with more jurisdictional risk.',
  },
  projections: [
    { year: 2026, productionOz: 3_450_000, aiscPerOz: 1250, growthCapex: 500_000_000, otherCashCosts: 220_000_000 },
    { year: 2027, productionOz: 3_500_000, aiscPerOz: 1280, growthCapex: 480_000_000, otherCashCosts: 225_000_000 },
    { year: 2028, productionOz: 3_550_000, aiscPerOz: 1310, growthCapex: 450_000_000, otherCashCosts: 230_000_000 },
    { year: 2029, productionOz: 3_500_000, aiscPerOz: 1340, growthCapex: 420_000_000, otherCashCosts: 235_000_000 },
    { year: 2030, productionOz: 3_450_000, aiscPerOz: 1370, growthCapex: 400_000_000, otherCashCosts: 240_000_000 },
  ],
  capitalAllocation: {
    effectiveTaxRatePct: 34,
    dividendPerShare: 1.76,
    buybackPayoutOfResidualFcfPct: 45,
    minCashBuffer: 700_000_000,
  },
  notes:
    'Balance sheet is the strongest among senior producers (net-debt-light), giving flexibility for opportunistic buybacks and continued dividend growth. Premium sector valuation is the main offset to consider versus peers.',
};
