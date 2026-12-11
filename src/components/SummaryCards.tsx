import type { ValuationResult } from '../types';
import { formatUsd, formatCompactNumber, formatYears, formatPct } from '../lib/format';

interface Props {
  result: ValuationResult;
}

function Card({ label, value, sub }: { label: string; value: string; sub?: string }) {
  return (
    <div className="rounded-xl border border-neutral-800 bg-neutral-900/60 p-4">
      <div className="text-xs uppercase tracking-wide text-neutral-500">{label}</div>
      <div className="mt-1 text-2xl font-semibold text-neutral-50">{value}</div>
      {sub && <div className="mt-0.5 text-xs text-neutral-500">{sub}</div>}
    </div>
  );
}

export function SummaryCards({ result }: Props) {
  const firstBaseYear = result.years.base[0];
  return (
    <div className="grid grid-cols-2 gap-3 sm:grid-cols-3 lg:grid-cols-6">
      <Card
        label="Fully diluted shares"
        value={formatCompactNumber(result.fullyDiluted.fullyDilutedShares)}
        sub={`${formatCompactNumber(result.fullyDiluted.basicShares)} basic + ITM dilution (treasury method)`}
      />
      <Card label="Market cap" value={formatUsd(result.marketCap, { compact: true })} sub="US$, treasury-method FD" />
      <Card label="Enterprise value" value={formatUsd(result.enterpriseValue, { compact: true })} sub="US$" />
      <Card label="Reserve life (P&P)" value={formatYears(result.reserveLifeYears)} sub="vs. near-term run-rate production" />
      <Card label="Resource life (M&I)" value={formatYears(result.resourceLifeYears)} sub="vs. near-term run-rate production" />
      <Card
        label={`${firstBaseYear.year} FCF yield (base)`}
        value={formatPct(firstBaseYear.fcfYieldPct)}
        sub={`${formatUsd(firstBaseYear.freeCashFlow, { compact: true })} FCF`}
      />
    </div>
  );
}
