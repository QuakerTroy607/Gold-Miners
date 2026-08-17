import type { GoldPriceScenarioName, YearResult } from '../types';
import { formatUsd, formatUsdPerShare, formatCompactNumber, formatPct } from '../lib/format';

interface Props {
  scenario: GoldPriceScenarioName;
  onScenarioChange: (s: GoldPriceScenarioName) => void;
  rows: YearResult[];
}

const SCENARIOS: { key: GoldPriceScenarioName; label: string; activeClass: string }[] = [
  { key: 'bear', label: 'Bear', activeClass: 'bg-red-500 text-red-950' },
  { key: 'base', label: 'Base', activeClass: 'bg-blue-500 text-blue-950' },
  { key: 'bull', label: 'Bull', activeClass: 'bg-green-500 text-green-950' },
];

export function FcfTable({ scenario, onScenarioChange, rows }: Props) {
  return (
    <div className="rounded-xl border border-neutral-800 bg-neutral-900/60 p-4">
      <div className="flex items-center justify-between">
        <h3 className="text-sm font-semibold text-neutral-200">FCF build & buyback projection</h3>
        <div className="flex gap-1">
          {SCENARIOS.map((s) => (
            <button
              key={s.key}
              type="button"
              onClick={() => onScenarioChange(s.key)}
              className={`rounded-full px-3 py-1 text-xs font-medium ${
                scenario === s.key ? s.activeClass : 'bg-neutral-800 text-neutral-400 hover:bg-neutral-700'
              }`}
            >
              {s.label}
            </button>
          ))}
        </div>
      </div>

      <div className="mt-3 overflow-x-auto">
        <table className="w-full min-w-[900px] text-right text-xs">
          <thead>
            <tr className="text-neutral-500">
              <th className="pb-1 text-left font-normal">Year</th>
              <th className="pb-1 font-normal">Gold price</th>
              <th className="pb-1 font-normal">Production</th>
              <th className="pb-1 font-normal">AISC</th>
              <th className="pb-1 font-normal">Revenue</th>
              <th className="pb-1 font-normal">Cash costs</th>
              <th className="pb-1 font-normal">Growth capex</th>
              <th className="pb-1 font-normal">Taxes</th>
              <th className="pb-1 font-normal">FCF</th>
              <th className="pb-1 font-normal">FCF/sh</th>
              <th className="pb-1 font-normal">FCF yield</th>
              <th className="pb-1 font-normal">Dividends</th>
              <th className="pb-1 font-normal">Buybacks</th>
              <th className="pb-1 font-normal">Shares o/s (EOY)</th>
            </tr>
          </thead>
          <tbody>
            {rows.map((r) => (
              <tr key={r.year} className="border-t border-neutral-800 text-neutral-200">
                <td className="py-1.5 text-left font-medium">{r.year}</td>
                <td className="py-1.5">{formatUsd(r.goldPrice)}</td>
                <td className="py-1.5">{formatCompactNumber(r.productionOz)}</td>
                <td className="py-1.5">{formatUsd(r.aiscPerOz)}</td>
                <td className="py-1.5">{formatUsd(r.revenue, { compact: true })}</td>
                <td className="py-1.5">{formatUsd(r.aiscCash + r.otherCashCosts, { compact: true })}</td>
                <td className="py-1.5">{formatUsd(r.growthCapex, { compact: true })}</td>
                <td className="py-1.5">{formatUsd(r.taxes, { compact: true })}</td>
                <td className="py-1.5 font-semibold text-amber-400">{formatUsd(r.freeCashFlow, { compact: true })}</td>
                <td className="py-1.5">{formatUsdPerShare(r.fcfPerShare)}</td>
                <td className="py-1.5">{formatPct(r.fcfYieldPct)}</td>
                <td className="py-1.5">{formatUsd(r.dividendsPaid, { compact: true })}</td>
                <td className="py-1.5">{formatUsd(r.buybackSpend, { compact: true })}</td>
                <td className="py-1.5">{formatCompactNumber(r.sharesOutstandingEndOfYear)}</td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>
      <p className="mt-2 text-xs text-neutral-500">
        Buybacks are assumed executed at today's share price and funded from residual FCF after
        dividends, subject to the minimum cash buffer — a simplification, since real buyback prices
        move with the share price path.
      </p>
    </div>
  );
}
