import type { ReactNode } from 'react';
import type {
  AismYearResult,
  CapitalMarketsYear,
  CompanyInputs,
  EquityIssuancePolicy,
  GoldPriceScenarioName,
  YearProjection,
} from '../types';
import { taxRateFor, withCapitalMarkets } from '../lib/valuation';
import {
  currencyPrefix,
  formatMillions,
  formatPct,
  formatSharesMillions,
  formatUsd,
} from '../lib/format';
import { ScenarioToggle } from './ScenarioToggle';

interface Props {
  inputs: CompanyInputs;
  onChange: (next: CompanyInputs) => void;
  rows: AismYearResult[];
  scenario: GoldPriceScenarioName;
  onScenarioChange: (s: GoldPriceScenarioName) => void;
}

type Tone = 'primary' | 'secondary' | 'key';

interface Row {
  label: string;
  tone: Tone;
  /** Plain-text value for CSV export. */
  csv: (r: AismYearResult, idx: number) => string | number;
  /** Rendered cell; defaults to the CSV value. */
  render?: (r: AismYearResult, idx: number) => ReactNode;
}

function CellInput({
  value,
  onChange,
  step = 1,
  width = 'w-20',
}: {
  value: number;
  onChange: (v: number) => void;
  step?: number;
  width?: string;
}) {
  return (
    <input
      type="number"
      step={step}
      value={Number.isFinite(value) ? value : 0}
      onChange={(e) => onChange(Number(e.target.value))}
      className={`${width} rounded border border-neutral-700 bg-neutral-800 px-1.5 py-0.5 text-right text-neutral-100 focus:border-amber-500 focus:outline-none`}
    />
  );
}

/** Round to a sensible number of decimals for display inside an input. */
function roundForInput(value: number, decimals: number): number {
  const f = 10 ** decimals;
  return Math.round(value * f) / f;
}

function yieldClass(v: number): string {
  return v < 0 ? 'text-red-400' : 'text-amber-400';
}

export function AismPanel({ inputs, onChange, rows, scenario, onScenarioChange }: Props) {
  const filled = withCapitalMarkets(inputs);
  const capitalMarkets = filled.capitalMarkets!;
  const issuance = filled.equityIssuance!;
  const currency = inputs.market.currency ?? 'USD';
  const ccy = currencyPrefix(currency);
  const isForeign = currency !== 'USD';
  const firstYear = rows[0]?.year;
  const lastYear = rows[rows.length - 1]?.year;

  function updateProjection(year: number, patch: Partial<YearProjection>) {
    onChange({
      ...filled,
      projections: inputs.projections.map((p) => (p.year === year ? { ...p, ...patch } : p)),
    });
  }

  function updateCapitalMarkets(year: number, patch: Partial<CapitalMarketsYear>) {
    onChange({
      ...filled,
      capitalMarkets: capitalMarkets.map((c) => (c.year === year ? { ...c, ...patch } : c)),
    });
  }

  function updateIssuance(patch: Partial<EquityIssuancePolicy>) {
    onChange({ ...filled, equityIssuance: { ...issuance, ...patch } });
  }

  const cm = (idx: number) => capitalMarkets[idx];
  const proj = (idx: number) => inputs.projections[idx];

  const sections: { title: string; rows: Row[] }[] = [
    {
      title: 'Operations',
      rows: [
        {
          label: 'Gold price (US$/oz)',
          tone: 'secondary',
          csv: (r) => r.goldPrice,
          render: (r) => formatUsd(r.goldPrice),
        },
        {
          label: 'Estimated annual production (oz)',
          tone: 'primary',
          csv: (r) => r.productionOz,
          render: (r) => (
            <CellInput
              value={r.productionOz}
              step={500}
              onChange={(v) => updateProjection(r.year, { productionOz: v })}
            />
          ),
        },
        {
          label: 'AISC (US$/oz)',
          tone: 'primary',
          csv: (r) => r.aiscPerOz,
          render: (r) => (
            <CellInput
              value={r.aiscPerOz}
              step={10}
              onChange={(v) => updateProjection(r.year, { aiscPerOz: v })}
            />
          ),
        },
        {
          label: 'AISM (US$M)',
          tone: 'key',
          csv: (r) => (r.aism / 1e6).toFixed(2),
          render: (r) => (
            <span className={r.aism < 0 ? 'text-red-400' : undefined}>{formatMillions(r.aism)}</span>
          ),
        },
      ],
    },
    {
      title: 'Valuation',
      rows: [
        {
          label: `Share price (${ccy})`,
          tone: 'primary',
          csv: (r) => r.sharePrice,
          render: (r) => (
            <CellInput
              value={r.sharePrice}
              step={0.01}
              onChange={(v) => updateCapitalMarkets(r.year, { sharePrice: v })}
            />
          ),
        },
        ...(isForeign
          ? [
              {
                label: `FX (${ccy} per US$1)`,
                tone: 'secondary' as const,
                csv: (r: AismYearResult) => r.fxPerUsd,
                render: (r: AismYearResult) => (
                  <CellInput
                    value={r.fxPerUsd}
                    step={0.01}
                    onChange={(v) => updateCapitalMarkets(r.year, { fxPerUsd: v })}
                  />
                ),
              },
            ]
          : []),
        {
          label: `Equity raised (${ccy}M)`,
          tone: 'secondary',
          csv: (_r, idx) => (cm(idx).fdSharesOverride !== undefined ? '' : cm(idx).equityRaised / 1e6),
          render: (r, idx) =>
            cm(idx).fdSharesOverride !== undefined ? (
              <span className="text-neutral-600">reported</span>
            ) : (
              <CellInput
                value={roundForInput(cm(idx).equityRaised / 1e6, 2)}
                step={5}
                onChange={(v) => updateCapitalMarkets(r.year, { equityRaised: v * 1e6 })}
              />
            ),
        },
        {
          label: 'Other dilution (M shares)',
          tone: 'secondary',
          csv: (_r, idx) =>
            cm(idx).fdSharesOverride !== undefined ? '' : cm(idx).otherDilutionShares / 1e6,
          render: (r, idx) =>
            cm(idx).fdSharesOverride !== undefined ? (
              <span className="text-neutral-600">reported</span>
            ) : (
              <CellInput
                value={roundForInput(cm(idx).otherDilutionShares / 1e6, 2)}
                step={0.5}
                onChange={(v) => updateCapitalMarkets(r.year, { otherDilutionShares: v * 1e6 })}
              />
            ),
        },
        {
          label: 'Fully diluted shares (M)',
          tone: 'primary',
          csv: (r) => (r.fullyDilutedShares / 1e6).toFixed(2),
          render: (r, idx) =>
            cm(idx).fdSharesOverride !== undefined ? (
              <CellInput
                value={roundForInput(r.fullyDilutedShares / 1e6, 2)}
                step={0.1}
                onChange={(v) => updateCapitalMarkets(r.year, { fdSharesOverride: v * 1e6 })}
              />
            ) : (
              <span title={r.sharesIssued > 0 ? `+${formatSharesMillions(r.sharesIssued)} from equity raise` : undefined}>
                {formatSharesMillions(r.fullyDilutedShares)}
              </span>
            ),
        },
        ...(isForeign
          ? [
              {
                label: `FD market cap (${ccy}M)`,
                tone: 'primary' as const,
                csv: (r: AismYearResult) => (r.fdMarketCapLocal / 1e6).toFixed(2),
                render: (r: AismYearResult) => formatMillions(r.fdMarketCapLocal, ccy),
              },
            ]
          : []),
        {
          label: 'FD market cap (US$M)',
          tone: isForeign ? 'secondary' : 'primary',
          csv: (r) => (r.fdMarketCapUsd / 1e6).toFixed(2),
          render: (r) => formatMillions(r.fdMarketCapUsd),
        },
        {
          label: 'AISM yield on FD market cap',
          tone: 'key',
          csv: (r) => r.aismYieldPct.toFixed(2),
          render: (r) => <span className={yieldClass(r.aismYieldPct)}>{formatPct(r.aismYieldPct)}</span>,
        },
      ],
    },
    {
      title: 'Tax',
      rows: [
        {
          label: 'Avg corporate tax rate (%)',
          tone: 'primary',
          csv: (r) => r.taxRatePct,
          render: (r, idx) => (
            <CellInput
              value={taxRateFor(inputs, proj(idx))}
              step={0.5}
              width="w-16"
              onChange={(v) => updateProjection(r.year, { taxRatePct: v })}
            />
          ),
        },
        {
          label: 'After-tax AISM (US$M)',
          tone: 'secondary',
          csv: (r) => (r.afterTaxAism / 1e6).toFixed(2),
          render: (r) => formatMillions(r.afterTaxAism),
        },
        {
          label: 'After-tax AISM yield',
          tone: 'secondary',
          csv: (r) => r.afterTaxAismYieldPct.toFixed(2),
          render: (r) => (
            <span className={yieldClass(r.afterTaxAismYieldPct)}>{formatPct(r.afterTaxAismYieldPct)}</span>
          ),
        },
      ],
    },
  ];

  function exportCsv() {
    const header = ['Metric', ...rows.map((r) => `${r.year}${r.isActual ? 'A' : 'E'}`)];
    const lines = [header];
    for (const section of sections) {
      for (const row of section.rows) {
        lines.push([row.label, ...rows.map((r, idx) => String(row.csv(r, idx)))]);
      }
    }
    const csv = lines
      .map((line) => line.map((cell) => (/[",\n]/.test(cell) ? `"${cell.replace(/"/g, '""')}"` : cell)).join(','))
      .join('\n');
    const url = URL.createObjectURL(new Blob([csv], { type: 'text/csv' }));
    const a = document.createElement('a');
    a.href = url;
    a.download = `${inputs.ticker}_aism_model_${scenario}_${firstYear}-${lastYear}.csv`;
    a.click();
    URL.revokeObjectURL(url);
  }

  const labelClass: Record<Tone, string> = {
    key: 'font-semibold text-neutral-100',
    primary: 'text-neutral-300',
    secondary: 'text-neutral-500',
  };
  const valueClass: Record<Tone, string> = {
    key: 'font-semibold text-neutral-50',
    primary: 'text-neutral-200',
    secondary: 'text-neutral-400',
  };

  return (
    <div className="rounded-xl border border-amber-900/40 bg-neutral-900/60 p-4">
      <div className="flex flex-wrap items-start justify-between gap-3">
        <div>
          <h3 className="text-sm font-semibold text-neutral-200">
            {inputs.ticker} AISM model · {firstYear}–{lastYear}
          </h3>
          <p className="mt-0.5 max-w-3xl text-xs text-neutral-500">
            AISM (all-in sustaining margin) = (gold price − AISC) × production. Yield is AISM over
            the year's fully diluted market cap (all options, warrants and RSUs counted). Estimate
            years hold the share price you set and roll FD shares forward through equity raises.
            Boxed cells are editable; A = actual, E = estimate.
          </p>
        </div>
        <div className="flex items-center gap-2">
          <ScenarioToggle scenario={scenario} onChange={onScenarioChange} />
          <button
            type="button"
            onClick={exportCsv}
            className="rounded-full border border-neutral-700 px-3 py-1 text-xs text-neutral-300 hover:border-neutral-500 hover:text-neutral-100"
          >
            Export CSV
          </button>
        </div>
      </div>

      <div className="mt-3 overflow-x-auto">
        <table className="w-full min-w-[980px] text-right text-xs tabular-nums">
          <thead>
            <tr className="text-neutral-500">
              <th className="pb-1 text-left font-normal">Metric</th>
              {rows.map((r) => (
                <th key={r.year} className="pb-1 font-normal">
                  <span className={r.isActual ? 'text-neutral-300' : undefined}>
                    {r.year}
                    {r.isActual ? 'A' : 'E'}
                  </span>
                </th>
              ))}
            </tr>
          </thead>
          {sections.map((section) => (
            <tbody key={section.title}>
              <tr>
                <td
                  colSpan={rows.length + 1}
                  className="pt-3 pb-1 text-left text-[11px] font-medium uppercase tracking-wide text-neutral-600"
                >
                  {section.title}
                </td>
              </tr>
              {section.rows.map((row) => (
                <tr
                  key={row.label}
                  className={`border-t border-neutral-800 ${row.tone === 'key' ? 'bg-amber-500/5' : ''}`}
                >
                  <td className={`whitespace-nowrap py-1 pr-3 text-left ${labelClass[row.tone]}`}>
                    {row.label}
                  </td>
                  {rows.map((r, idx) => (
                    <td key={r.year} className={`py-1 ${valueClass[row.tone]}`}>
                      {row.render ? row.render(r, idx) : row.csv(r, idx)}
                    </td>
                  ))}
                </tr>
              ))}
            </tbody>
          ))}
        </table>
      </div>

      <div className="mt-3 flex flex-wrap items-end gap-4 border-t border-neutral-800 pt-3">
        <label className="flex flex-col gap-1">
          <span className="text-xs text-neutral-500">New equity issue discount (%)</span>
          <CellInput
            value={issuance.issueDiscountPct}
            step={1}
            width="w-24"
            onChange={(v) => updateIssuance({ issueDiscountPct: v })}
          />
        </label>
        <label className="flex flex-col gap-1">
          <span className="text-xs text-neutral-500">Warrant coverage on new equity (%)</span>
          <CellInput
            value={issuance.warrantCoveragePct}
            step={5}
            width="w-24"
            onChange={(v) => updateIssuance({ warrantCoveragePct: v })}
          />
        </label>
        <p className="min-w-[240px] flex-1 text-xs text-neutral-500">
          New FD shares = equity raised ÷ (share price × (1 − discount)) × (1 + warrant coverage).
          AISM is before growth capex, exploration outside AISC, interest and tax; the after-tax
          rows apply the year's average corporate tax rate to positive AISM only.
        </p>
      </div>
    </div>
  );
}
