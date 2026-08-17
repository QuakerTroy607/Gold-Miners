import type {
  CompanyInputs,
  FullyDilutedShareResult,
  GoldPriceScenarioName,
  GoldPriceYear,
  ValuationResult,
  YearResult,
} from '../types';

const SCENARIOS: GoldPriceScenarioName[] = ['bear', 'base', 'bull'];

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
 * share price path, which this model does not forecast).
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
    const taxes = Math.max(0, pretaxCashFlow) * (capitalAllocation.effectiveTaxRatePct / 100);
    const freeCashFlow = pretaxCashFlow - taxes;

    const fcfPerShare = sharesOutstanding > 0 ? freeCashFlow / sharesOutstanding : 0;
    const fcfYieldPct = marketCap > 0 ? (freeCashFlow / marketCap) * 100 : 0;

    const dividendsPaid = capitalAllocation.dividendPerShare * sharesOutstanding;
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
    const sharesRepurchased =
      inputs.market.sharePrice > 0 ? buybackSpend / inputs.market.sharePrice : 0;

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

export function runValuation(
  inputs: CompanyInputs,
  goldPrices: GoldPriceYear[],
): ValuationResult {
  const fullyDiluted = computeFullyDilutedShares(inputs);
  const marketCap = fullyDiluted.fullyDilutedShares * inputs.market.sharePrice;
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

  return {
    fullyDiluted,
    marketCap,
    enterpriseValue,
    reserveLifeYears: computeReserveLifeYears(inputs),
    resourceLifeYears: computeResourceLifeYears(inputs),
    years,
  };
}
