import type { CompanyInputs } from '../types';
import { formatCompactNumber, formatUsd, formatYears } from '../lib/format';

interface Props {
  inputs: CompanyInputs;
  onChange: (next: CompanyInputs) => void;
  reserveLifeYears: number;
  resourceLifeYears: number;
}

export function ReserveResourcePanel({ inputs, onChange, reserveLifeYears, resourceLifeYears }: Props) {
  const { reserves } = inputs;

  function set<K extends keyof typeof reserves>(key: K, value: (typeof reserves)[K]) {
    onChange({ ...inputs, reserves: { ...reserves, [key]: value } });
  }

  return (
    <div className="rounded-xl border border-neutral-800 bg-neutral-900/60 p-4">
      <h3 className="text-sm font-semibold text-neutral-200">Reserve & resource life</h3>

      <div className="mt-3 grid grid-cols-2 gap-4 sm:grid-cols-4">
        <div>
          <div className="text-xs text-neutral-500">P&P reserves (oz)</div>
          <input
            type="number"
            value={reserves.provenProbableReservesOz}
            onChange={(e) => set('provenProbableReservesOz', Number(e.target.value))}
            className="mt-1 w-full rounded border border-neutral-700 bg-neutral-800 px-2 py-1 text-sm text-neutral-100 focus:border-amber-500 focus:outline-none"
          />
          <div className="mt-1 text-xs text-neutral-500">{formatCompactNumber(reserves.provenProbableReservesOz)} oz</div>
        </div>
        <div>
          <div className="text-xs text-neutral-500">M&I resources (oz)</div>
          <input
            type="number"
            value={reserves.measuredIndicatedResourcesOz}
            onChange={(e) => set('measuredIndicatedResourcesOz', Number(e.target.value))}
            className="mt-1 w-full rounded border border-neutral-700 bg-neutral-800 px-2 py-1 text-sm text-neutral-100 focus:border-amber-500 focus:outline-none"
          />
          <div className="mt-1 text-xs text-neutral-500">{formatCompactNumber(reserves.measuredIndicatedResourcesOz)} oz</div>
        </div>
        <div>
          <div className="text-xs text-neutral-500">Inferred resources (oz)</div>
          <input
            type="number"
            value={reserves.inferredResourcesOz}
            onChange={(e) => set('inferredResourcesOz', Number(e.target.value))}
            className="mt-1 w-full rounded border border-neutral-700 bg-neutral-800 px-2 py-1 text-sm text-neutral-100 focus:border-amber-500 focus:outline-none"
          />
          <div className="mt-1 text-xs text-neutral-500">{formatCompactNumber(reserves.inferredResourcesOz)} oz</div>
        </div>
        <div>
          <div className="text-xs text-neutral-500">Reserve gold price assumption</div>
          <input
            type="number"
            value={reserves.reserveGoldPriceAssumption}
            onChange={(e) => set('reserveGoldPriceAssumption', Number(e.target.value))}
            className="mt-1 w-full rounded border border-neutral-700 bg-neutral-800 px-2 py-1 text-sm text-neutral-100 focus:border-amber-500 focus:outline-none"
          />
          <div className="mt-1 text-xs text-neutral-500">{formatUsd(reserves.reserveGoldPriceAssumption)}/oz</div>
        </div>
      </div>

      <div className="mt-4 flex flex-wrap gap-4">
        <div className="rounded-lg bg-neutral-800/60 px-3 py-2">
          <div className="text-xs text-neutral-500">Reserve life (P&P / near-term run-rate)</div>
          <div className="text-lg font-semibold text-amber-400">{formatYears(reserveLifeYears)}</div>
        </div>
        <div className="rounded-lg bg-neutral-800/60 px-3 py-2">
          <div className="text-xs text-neutral-500">Resource life (M&I / near-term run-rate)</div>
          <div className="text-lg font-semibold text-amber-400">{formatYears(resourceLifeYears)}</div>
        </div>
      </div>

      <div className="mt-4">
        <div className="text-xs text-neutral-500">Reserve/resource commentary</div>
        <textarea
          value={reserves.commentary}
          onChange={(e) => set('commentary', e.target.value)}
          rows={4}
          className="mt-1 w-full resize-y rounded border border-neutral-700 bg-neutral-800 px-2 py-1.5 text-sm leading-relaxed text-neutral-200 focus:border-amber-500 focus:outline-none"
        />
      </div>

      <div className="mt-3">
        <div className="text-xs text-neutral-500">Company notes</div>
        <textarea
          value={inputs.notes}
          onChange={(e) => onChange({ ...inputs, notes: e.target.value })}
          rows={3}
          className="mt-1 w-full resize-y rounded border border-neutral-700 bg-neutral-800 px-2 py-1.5 text-sm leading-relaxed text-neutral-200 focus:border-amber-500 focus:outline-none"
        />
      </div>
    </div>
  );
}
