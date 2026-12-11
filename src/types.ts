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

export type ListingCurrency = 'USD' | 'CAD';

export interface MarketData {
  /**
   * Current share price in the listing currency (`currency`), used for market cap and FCF yield.
   * Option/warrant strike and convertible conversion prices are in the same currency.
   * Editable — update as of your valuation date.
   */
  sharePrice: number;
  asOfDate: string;
  /** Currency the shares trade in. Defaults to USD. Every other money field in the model is USD. */
  currency?: ListingCurrency;
  /** Listing-currency units per US$1 (e.g. 1.42 for C$). Defaults to 1. */
  fxPerUsd?: number;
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
  /**
   * Average effective corporate tax rate for the year (%), including mining taxes. Falls back to
   * `capitalAllocation.effectiveTaxRatePct` when unset. Used by both the FCF and AISM models.
   */
  taxRatePct?: number;
}

/**
 * Per-year capital markets assumptions for the AISM model: what the equity is assumed to trade at
 * and how the fully diluted share count evolves (equity raises, SBC, warrant expiries).
 */
export interface CapitalMarketsYear {
  year: number;
  /** True for years whose share price / share count are reported actuals rather than estimates. */
  isActual?: boolean;
  /** Year-end share price in the listing currency (actual close, or an assumption for estimate years). */
  sharePrice: number;
  /** Listing-currency units per US$1 for the year (1 for US$ listings). */
  fxPerUsd: number;
  /**
   * Reported year-end fully diluted share count (all options, warrants, RSUs and convertibles).
   * When set it is used as-is; otherwise the count is rolled forward from the prior year.
   */
  fdSharesOverride?: number;
  /** Gross equity raised in the year, listing currency. Issued at sharePrice less the issue discount. */
  equityRaised: number;
  /** Other net change in FD shares (SBC grants, warrant/option expiries as negatives), in shares. */
  otherDilutionShares: number;
}

export interface EquityIssuancePolicy {
  /** Discount to the year's share price at which new equity is assumed to be issued (%). */
  issueDiscountPct: number;
  /** Warrants issued per new share (%, e.g. 50 for half-warrant units). Warrants count toward FD. */
  warrantCoveragePct: number;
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
  /** Annualized dividend per share (listing currency), assumed flat over the projection. */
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
  /** Per-year share price / dilution path for the AISM model. Defaults to today's price, no dilution. */
  capitalMarkets?: CapitalMarketsYear[];
  /** Terms assumed for future equity raises in the AISM model. Defaults to no discount, no warrants. */
  equityIssuance?: EquityIssuancePolicy;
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

/**
 * One year of the AISM (all-in sustaining margin) model for a single gold price scenario.
 * AISM = (gold price − AISC) × production: cash margin before growth capex, exploration
 * outside AISC, financing and tax.
 */
export interface AismYearResult {
  year: number;
  isActual: boolean;
  goldPrice: number;
  productionOz: number;
  aiscPerOz: number;
  /** All-in sustaining margin, USD. */
  aism: number;
  /** Year-end share price, listing currency. */
  sharePrice: number;
  fxPerUsd: number;
  /** Fully diluted shares (all-in: every option, warrant, RSU and convertible counted). */
  fullyDilutedShares: number;
  /** New FD shares from the year's equity raise (shares plus attached warrants). */
  sharesIssued: number;
  /** FD market cap, listing currency. */
  fdMarketCapLocal: number;
  /** FD market cap, USD. */
  fdMarketCapUsd: number;
  /** AISM / FD market cap (USD), %. */
  aismYieldPct: number;
  /** Average effective corporate tax rate applied, %. */
  taxRatePct: number;
  /** AISM less tax at the average rate (no tax credit on negative AISM), USD. */
  afterTaxAism: number;
  afterTaxAismYieldPct: number;
}

export interface ValuationResult {
  fullyDiluted: FullyDilutedShareResult;
  /** FD (treasury method) market cap, USD. */
  marketCap: number;
  enterpriseValue: number;
  reserveLifeYears: number;
  resourceLifeYears: number;
  years: Record<GoldPriceScenarioName, YearResult[]>;
  aism: Record<GoldPriceScenarioName, AismYearResult[]>;
}
