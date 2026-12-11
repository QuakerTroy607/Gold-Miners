import type {
  AismYearResult,
  CapitalMarketsYear,
  CompanyInputs,
  EquityIssuancePolicy,
  FullyDilutedShareResult,
  GoldPriceScenarioName,
  GoldPriceYear,
  ValuationResult,
  YearProjection,
  YearResult,
} from '../types';

const SCENARIOS: GoldPriceScenarioName[] = ['bear', 'base', 'bull'];

const DEFAULT_EQUITY_ISSUANCE: EquityIssuancePolicy = { issueDiscountPct: 0, warrantCoveragePct: 0 };

/** Listing-currency units per US$1 for today's share price (1 for US$ listings). */
export function currentFxPerUsd(inputs: CompanyInputs): number {
  const fx = inputs.market.fxPerUsd ?? 1;
  return fx > 0 ? fx : 1;
}

/** The year's average corporate tax rate (%): per-year override, else the flat effective rate. */
export function taxRateFor(inputs: CompanyInputs, projection: YearProjection): number {
  return projection.taxRatePct ?? inputs.capitalAllocation.effectiveTaxRatePct;
}

/**
 * Treasury stock method for options: only in-the-money tranches are dilutive,
 * and only the "net" shares (after using assumed proceeds to buy back shares
 * at the current price) count.
 */
export function computeFullyDilutedShares(
  inputs: CompanyInputs,
): FullyDilutedShareResult {
  const price = inputs.market.sharePrice;
  const basicShares = inputs.shares.basicSharesOutstanding;
  const rsuShares = inputs.shares.restrictedShareUnits;

  const netOptionShares = inputs.shares.options.reduce((sum, tranche) => {
    if (tranche.strikePrice >= price || price <= 0) return sum;
    const netDilution = tranche.count * (1 - tranche.strikePrice / price);
    return sum + netDilution;
  }, 0);

  const convertibleShares = inputs.shares.convertibleNotes.reduce(
    (sum, note) => {
      if (note.conversionPrice >= price || price <= 0) return sum;
      return sum + note.principal / note.conversionPrice;
    },
    0,
  );

  const fullyDilutedShares =
    basicShares + rsuShares + netOptionShares + convertibleShares;

  return {
    basicShares,
    netOptionShares,
    rsuShares,
    convertibleShares,
    fullyDilutedShares,
  };
}

/**
 * "All-in" fully diluted count, the convention for junior miners: every option, warrant, RSU and
 * convertible is counted regardless of strike (no treasury-method netting).
 */
export function computeAllInFullyDilutedShares(inputs: CompanyInputs): number {
  const { shares } = inputs;
  const options = shares.options.reduce((sum, t) => sum + t.count, 0);
  const convertibles = shares.convertibleNotes.reduce(
    (sum, n) => sum + (n.conversionPrice > 0 ? n.principal / n.conversionPrice : 0),
    0,
  );
  return shares.basicSharesOutstanding + shares.restrictedShareUnits + options + convertibles;
}

/**
 * Default capital markets path for companies without explicit per-year assumptions: today's share
 * price and FX held flat, today's all-in FD count, no equity raises or other dilution.
 */
export function buildDefaultCapitalMarkets(inputs: CompanyInputs): CapitalMarketsYear[] {
  const fdShares = computeAllInFullyDilutedShares(inputs);
  return inputs.projections.map((p, idx) => ({
    year: p.year,
    sharePrice: inputs.market.sharePrice,
    fxPerUsd: currentFxPerUsd(inputs),
    fdSharesOverride: idx === 0 ? fdShares : undefined,
    equityRaised: 0,
    otherDilutionShares: 0,
  }));
}

/** Fills in any capital markets years missing for the company's projection years. */
export function withCapitalMarkets(inputs: CompanyInputs): CompanyInputs {
  const defaults = buildDefaultCapitalMarkets(inputs);
  const existing = inputs.capitalMarkets ?? [];
  const capitalMarkets = defaults.map((d) => existing.find((c) => c.year === d.year) ?? d);
  return {
    ...inputs,
    capitalMarkets,
    equityIssuance: inputs.equityIssuance ?? { ...DEFAULT_EQUITY_ISSUANCE },
  };
}

export function computeReserveLifeYears(inputs: CompanyInputs): number {
  const annualProduction = averageNearTermProduction(inputs);
  if (annualProduction <= 0) return 0;
  return inputs.reserves.provenProbableReservesOz / annualProduction;
}

export function computeResourceLifeYears(inputs: CompanyInputs): number {
  const annualProduction = averageNearTermProduction(inputs);
  if (annualProduction <= 0) return 0;
  return inputs.reserves.measuredIndicatedResourcesOz / annualProduction;
}

function averageNearTermProduction(inputs: CompanyInputs): number {
  const nearTerm = inputs.projections.slice(0, 3);
  if (nearTerm.length === 0) return 0;
  return (
    nearTerm.reduce((sum, y) => sum + y.productionOz, 0) / nearTerm.length
  );
}

function goldPriceFor(
  goldPrices: GoldPriceYear[],
  year: number,
  scenario: GoldPriceScenarioName,
): number {
  const match = goldPrices.find((g) => g.year === year);
  return match ? match[scenario] : 0;
}

/**
 * Projects FCF, FCF/share, FCF yield, and buyback activity year by year for a
 * single gold price scenario. Buybacks are funded from residual FCF (after
 * dividends) subject to a minimum cash buffer, and are assumed executed at
 * today's share price (a simplification — real buyback prices vary with the
 * share price path, which this model does not forecast). Taxes use each
 * year's average corporate tax rate.
 */
function projectScenario(
  inputs: CompanyInputs,
  goldPrices: GoldPriceYear[],
  scenario: GoldPriceScenarioName,
  fullyDilutedShares: number,
  marketCap: number,
): YearResult[] {
  const { capitalAllocation } = inputs;
  let sharesOutstanding = fullyDilutedShares;
  let cashBalance = inputs.balanceSheet.cashAndEquivalents;

  return inputs.projections.map((yearProjection) => {
    const goldPrice = goldPriceFor(goldPrices, yearProjection.year, scenario);
    const revenue = yearProjection.productionOz * goldPrice;
    const aiscCash = yearProjection.productionOz * yearProjection.aiscPerOz;
    const pretaxCashFlow =
      revenue -
      aiscCash -
      yearProjection.otherCashCosts -
      yearProjection.growthCapex;
    const taxes = Math.max(0, pretaxCashFlow) * (taxRateFor(inputs, yearProjection) / 100);
    const freeCashFlow = pretaxCashFlow - taxes;

    const fcfPerShare = sharesOutstanding > 0 ? freeCashFlow / sharesOutstanding : 0;
    const fcfYieldPct = marketCap > 0 ? (freeCashFlow / marketCap) * 100 : 0;

    const dividendsPaid =
      (capitalAllocation.dividendPerShare / currentFxPerUsd(inputs)) * sharesOutstanding;
    const residualFcf = freeCashFlow - dividendsPaid;

    const cashAfterOperatingAndDividends = cashBalance + freeCashFlow - dividendsPaid;
    const availableForBuyback = Math.max(
      0,
      cashAfterOperatingAndDividends - capitalAllocation.minCashBuffer,
    );
    const desiredBuyback = Math.max(
      0,
      residualFcf * (capitalAllocation.buybackPayoutOfResidualFcfPct / 100),
    );
    const buybackSpend = Math.min(desiredBuyback, availableForBuyback);
    const sharePriceUsd = inputs.market.sharePrice / currentFxPerUsd(inputs);
    const sharesRepurchased = sharePriceUsd > 0 ? buybackSpend / sharePriceUsd : 0;

    cashBalance = cashAfterOperatingAndDividends - buybackSpend;
    sharesOutstanding = Math.max(0, sharesOutstanding - sharesRepurchased);

    const result: YearResult = {
      year: yearProjection.year,
      goldPrice,
      productionOz: yearProjection.productionOz,
      aiscPerOz: yearProjection.aiscPerOz,
      revenue,
      aiscCash,
      otherCashCosts: yearProjection.otherCashCosts,
      growthCapex: yearProjection.growthCapex,
      pretaxCashFlow,
      taxes,
      freeCashFlow,
      fcfPerShare,
      fcfYieldPct,
      dividendsPaid,
      residualFcf,
      buybackSpend,
      sharesRepurchased,
      sharesOutstandingEndOfYear: sharesOutstanding,
    };
    return result;
  });
}

/**
 * Rolls the fully diluted share count, share price and FD market cap forward year by year. Scenario
 * independent: the share price path is an explicit assumption, not derived from the gold price.
 */
export function projectCapitalMarkets(inputs: CompanyInputs) {
  const filled = withCapitalMarkets(inputs);
  const capitalMarkets = filled.capitalMarkets ?? [];
  const issuance = filled.equityIssuance ?? DEFAULT_EQUITY_ISSUANCE;
  let fdShares = computeAllInFullyDilutedShares(inputs);

  return inputs.projections.map((p) => {
    const cm = capitalMarkets.find((c) => c.year === p.year)!;
    const issuePrice = cm.sharePrice * (1 - issuance.issueDiscountPct / 100);
    const newShares = issuePrice > 0 ? cm.equityRaised / issuePrice : 0;
    const sharesIssued = newShares * (1 + issuance.warrantCoveragePct / 100);

    fdShares =
      cm.fdSharesOverride !== undefined
        ? cm.fdSharesOverride
        : Math.max(0, fdShares + sharesIssued + cm.otherDilutionShares);

    const fxPerUsd = cm.fxPerUsd > 0 ? cm.fxPerUsd : 1;
    const fdMarketCapLocal = fdShares * cm.sharePrice;
    return {
      year: p.year,
      isActual: cm.isActual ?? false,
      sharePrice: cm.sharePrice,
      fxPerUsd,
      fullyDilutedShares: fdShares,
      sharesIssued: cm.fdSharesOverride !== undefined ? 0 : sharesIssued,
      fdMarketCapLocal,
      fdMarketCapUsd: fdMarketCapLocal / fxPerUsd,
    };
  });
}

/**
 * AISM model for one gold price scenario: AISM = (gold price − AISC) × production, its yield on the
 * year's fully diluted market cap, and the same after tax at the year's average corporate tax rate.
 */
function projectAism(
  inputs: CompanyInputs,
  goldPrices: GoldPriceYear[],
  scenario: GoldPriceScenarioName,
  capitalPath: ReturnType<typeof projectCapitalMarkets>,
): AismYearResult[] {
  return inputs.projections.map((p, idx) => {
    const cap = capitalPath[idx];
    const goldPrice = goldPriceFor(goldPrices, p.year, scenario);
    const aism = (goldPrice - p.aiscPerOz) * p.productionOz;
    const taxRatePct = taxRateFor(inputs, p);
    const afterTaxAism = aism - Math.max(0, aism) * (taxRatePct / 100);
    const yieldOn = (v: number) => (cap.fdMarketCapUsd > 0 ? (v / cap.fdMarketCapUsd) * 100 : 0);
    return {
      ...cap,
      goldPrice,
      productionOz: p.productionOz,
      aiscPerOz: p.aiscPerOz,
      aism,
      aismYieldPct: yieldOn(aism),
      taxRatePct,
      afterTaxAism,
      afterTaxAismYieldPct: yieldOn(afterTaxAism),
    };
  });
}

export function runValuation(
  inputs: CompanyInputs,
  goldPrices: GoldPriceYear[],
): ValuationResult {
  const fullyDiluted = computeFullyDilutedShares(inputs);
  const marketCap =
    (fullyDiluted.fullyDilutedShares * inputs.market.sharePrice) / currentFxPerUsd(inputs);
  const enterpriseValue =
    marketCap +
    inputs.balanceSheet.totalDebt +
    inputs.balanceSheet.streamingObligations -
    inputs.balanceSheet.cashAndEquivalents;

  const years = SCENARIOS.reduce(
    (acc, scenario) => {
      acc[scenario] = projectScenario(
        inputs,
        goldPrices,
        scenario,
        fullyDiluted.fullyDilutedShares,
        marketCap,
      );
      return acc;
    },
    {} as Record<GoldPriceScenarioName, YearResult[]>,
  );

  const capitalPath = projectCapitalMarkets(inputs);
  const aism = SCENARIOS.reduce(
    (acc, scenario) => {
      acc[scenario] = projectAism(inputs, goldPrices, scenario, capitalPath);
      return acc;
    },
    {} as Record<GoldPriceScenarioName, AismYearResult[]>,
  );

  return {
    fullyDiluted,
    marketCap,
    enterpriseValue,
    reserveLifeYears: computeReserveLifeYears(inputs),
    resourceLifeYears: computeResourceLifeYears(inputs),
    years,
    aism,
  };
}
