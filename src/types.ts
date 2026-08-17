// Core data model for the gold mining valuation tool.
// All figures are USD unless a company specifies otherwise, and per-ounce figures are USD/oz.

export interface DilutiveOptionTranche {
  /** Number of options/warrants in the tranche. */
  count: number;
  /** Weighted-average exercise (strike) price. */
  strikePrice: number;
}

export interface ConvertibleNote {
  /** Face value outstanding. */
  principal: number;
  /** Conversion price (principal / conversionPrice = shares issuable). */
  conversionPrice: number;
}

export interface ShareStructure {
  /** Basic shares outstanding (most recent filing). */
  basicSharesOutstanding: number;
  /** RSUs / PSUs / DSUs treated as already earned or expected to vest — added 1:1, no strike price. */
  restrictedShareUnits: number;
  /** Options and warrants, dilutive under the treasury stock method. */
  options: DilutiveOptionTranche[];
  /** Convertible notes, dilutive if converting is more dilutive than repaying (if-converted method). */
  convertibleNotes: ConvertibleNote[];
}

export interface BalanceSheet {
  cashAndEquivalents: number;
  totalDebt: number;
  /** Present value of gold/silver stream & royalty buy-down obligations, if disclosed. */
  streamingObligations: number;
}

export interface MarketData {
  /** Current share price, used for market cap and FCF yield. Editable — update as of your valuation date. */
  sharePrice: number;
  asOfDate: string;
}

export interface ReserveResourceStatement {
  /** Proven + probable reserves, attributable, in ounces. */
  provenProbableReservesOz: number;
  /** Measured + indicated resources (inclusive of reserves, as most companies report), in ounces. */
  measuredIndicatedResourcesOz: number;
  /** Inferred resources, in ounces. */
  inferredResourcesOz: number;
  /** Gold price assumption the company used to estimate reserves (e.g. $1,400/oz). */
  reserveGoldPriceAssumption: number;
  /** Free-text commentary on reserve replacement track record, exploration upside, jurisdictions, etc. */
  commentary: string;
}

export interface YearProjection {
  year: number;
  /** Attributable gold production, ounces. */
  productionOz: number;
  /** All-in sustaining cost, USD/oz. */
  aiscPerOz: number;
  /** Non-sustaining / growth capex for the year, USD. */
  growthCapex: number;
  /** Corporate G&A, exploration, and other cash costs not captured in AISC, USD. */
  otherCashCosts: number;
}

export type GoldPriceScenarioName = 'bear' | 'base' | 'bull';

export interface GoldPriceYear {
  year: number;
  bear: number;
  base: number;
  bull: number;
}

export interface CapitalAllocationPolicy {
  /** Effective cash tax rate applied to pre-tax FCF. */
  effectiveTaxRatePct: number;
  /** Annualized dividend per share, assumed flat unless the user edits future years elsewhere. */
  dividendPerShare: number;
  /** Share of *residual* FCF (after dividends) management is assumed to allocate to buybacks. */
  buybackPayoutOfResidualFcfPct: number;
  /** Minimum cash balance management targets before allocating to buybacks (buybacks pause below this). */
  minCashBuffer: number;
}

export interface CompanyInputs {
  id: string;
  name: string;
  ticker: string;
  shares: ShareStructure;
  balanceSheet: BalanceSheet;
  market: MarketData;
  reserves: ReserveResourceStatement;
  /** Per-year operating projection, one entry per projection year, ordered ascending. */
  projections: YearProjection[];
  capitalAllocation: CapitalAllocationPolicy;
  /** Free-text notes on the company (jurisdiction mix, single-asset risk, M&A optionality, etc). */
  notes: string;
}

// ---- Derived / computed output types ----

export interface FullyDilutedShareResult {
  basicShares: number;
  netOptionShares: number;
  rsuShares: number;
  convertibleShares: number;
  fullyDilutedShares: number;
}

export interface YearResult {
  year: number;
  goldPrice: number;
  productionOz: number;
  aiscPerOz: number;
  revenue: number;
  aiscCash: number;
  otherCashCosts: number;
  growthCapex: number;
  pretaxCashFlow: number;
  taxes: number;
  freeCashFlow: number;
  fcfPerShare: number;
  fcfYieldPct: number;
  dividendsPaid: number;
  residualFcf: number;
  buybackSpend: number;
  sharesRepurchased: number;
  sharesOutstandingEndOfYear: number;
}

export interface ValuationResult {
  fullyDiluted: FullyDilutedShareResult;
  marketCap: number;
  enterpriseValue: number;
  reserveLifeYears: number;
  resourceLifeYears: number;
  years: Record<GoldPriceScenarioName, YearResult[]>;
}
