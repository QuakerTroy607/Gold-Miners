import type { CompanyInputs } from '../types';
import { formatCompactNumber } from '../lib/format';
import { taxRateFor } from '../lib/valuation';

interface Props {
  inputs: CompanyInputs;
  onChange: (next: CompanyInputs) => void;
}

type NumericField = 'productionOz' | 'aiscPerOz' | 'growthCapex' | 'otherCashCosts';

const FIELDS: { key: NumericField; label: string; step?: number }[] = [
  { key: 'productionOz', label: 'Production (oz)' },
  { key: 'aiscPerOz', label: 'AISC ($/oz)', step: 1 },
  { key: 'growthCapex', label: 'Growth capex ($)' },
  { key: 'otherCashCosts', label: 'Other cash costs ($)' },
];

export function ProjectionsPanel({ inputs, onChange }: Props) {
  function updateCell(year: number, field: NumericField | 'taxRatePct', value: number) {
    onChange({
      ...inputs,
      projections: inputs.projections.map((p) => (p.year === year ? { ...p, [field]: value } : p)),
    });
  }

  return (
    <div className="rounded-xl border border-neutral-800 bg-neutral-900/60 p-4">
      <h3 className="text-sm font-semibold text-neutral-200">Production & AISC projections</h3>
      <p className="mt-0.5 text-xs text-neutral-500">
        Attributable production and all-in sustaining cost guidance, by year (US$). Growth capex and
        other cash costs (G&A, exploration) feed the FCF build; the average corporate tax rate feeds
        both the FCF and AISM models.
      </p>
      <div className="mt-3 overflow-x-auto">
        <table className="w-full min-w-[560px] text-right text-xs">
          <thead>
            <tr className="text-neutral-500">
              <th className="pb-1 text-left font-normal">Metric</th>
              {inputs.projections.map((p) => (
                <th key={p.year} className="pb-1 font-normal">
                  {p.year}
                </th>
              ))}
            </tr>
          </thead>
          <tbody>
            {FIELDS.map((f) => (
              <tr key={f.key} className="border-t border-neutral-800">
                <td className="py-1 text-left text-neutral-400">{f.label}</td>
                {inputs.projections.map((p) => (
                  <td key={p.year} className="py-1">
                    <input
                      type="number"
                      step={f.step ?? 1}
                      value={p[f.key]}
                      onChange={(e) => updateCell(p.year, f.key, Number(e.target.value))}
                      className="w-24 rounded border border-neutral-700 bg-neutral-800 px-1.5 py-0.5 text-right text-neutral-100 focus:border-amber-500 focus:outline-none"
                    />
                  </td>
                ))}
              </tr>
            ))}
            <tr className="border-t border-neutral-800">
              <td className="py-1 text-left text-neutral-400">Avg corp. tax rate (%)</td>
              {inputs.projections.map((p) => (
                <td key={p.year} className="py-1">
                  <input
                    type="number"
                    step={0.5}
                    value={taxRateFor(inputs, p)}
                    onChange={(e) => updateCell(p.year, 'taxRatePct', Number(e.target.value))}
                    className="w-24 rounded border border-neutral-700 bg-neutral-800 px-1.5 py-0.5 text-right text-neutral-100 focus:border-amber-500 focus:outline-none"
                  />
                </td>
              ))}
            </tr>
            <tr className="border-t border-neutral-800 text-neutral-500">
              <td className="py-1 text-left">Production (readable)</td>
              {inputs.projections.map((p) => (
                <td key={p.year} className="py-1">
                  {formatCompactNumber(p.productionOz)}
                </td>
              ))}
            </tr>
          </tbody>
        </table>
      </div>
    </div>
  );
}
