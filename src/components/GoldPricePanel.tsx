import {
  CartesianGrid,
  Line,
  LineChart,
  ResponsiveContainer,
  Tooltip,
  XAxis,
  YAxis,
} from 'recharts';
import type { GoldPriceYear } from '../types';

interface Props {
  goldPrices: GoldPriceYear[];
  onChange: (next: GoldPriceYear[]) => void;
}

const SCENARIO_COLORS = { bear: '#f87171', base: '#60a5fa', bull: '#4ade80' } as const;

export function GoldPricePanel({ goldPrices, onChange }: Props) {
  function updateCell(year: number, field: 'bear' | 'base' | 'bull', value: number) {
    onChange(
      goldPrices.map((g) => (g.year === year ? { ...g, [field]: value } : g)),
    );
  }

  return (
    <div className="rounded-xl border border-neutral-800 bg-neutral-900/60 p-4">
      <h3 className="text-sm font-semibold text-neutral-200">Gold price projections (USD/oz)</h3>
      <p className="mt-0.5 text-xs text-neutral-500">
        Shared across companies. Edit any cell to update all charts and tables.
      </p>
      <div className="mt-3 h-48 w-full">
        <ResponsiveContainer width="100%" height="100%">
          <LineChart data={goldPrices} margin={{ top: 4, right: 8, left: -16, bottom: 0 }}>
            <CartesianGrid strokeDasharray="3 3" stroke="#27272a" />
            <XAxis dataKey="year" stroke="#71717a" fontSize={12} />
            <YAxis stroke="#71717a" fontSize={12} domain={['auto', 'auto']} />
            <Tooltip
              contentStyle={{ background: '#18181b', border: '1px solid #3f3f46', fontSize: 12 }}
              formatter={(v) => `$${Number(v).toLocaleString()}`}
            />
            <Line type="monotone" dataKey="bull" stroke={SCENARIO_COLORS.bull} strokeWidth={2} dot={false} name="Bull" />
            <Line type="monotone" dataKey="base" stroke={SCENARIO_COLORS.base} strokeWidth={2} dot={false} name="Base" />
            <Line type="monotone" dataKey="bear" stroke={SCENARIO_COLORS.bear} strokeWidth={2} dot={false} name="Bear" />
          </LineChart>
        </ResponsiveContainer>
      </div>
      <div className="mt-3 overflow-x-auto">
        <table className="w-full min-w-[420px] text-right text-xs">
          <thead>
            <tr className="text-neutral-500">
              <th className="pb-1 text-left font-normal">Year</th>
              <th className="pb-1 font-normal" style={{ color: SCENARIO_COLORS.bear }}>Bear</th>
              <th className="pb-1 font-normal" style={{ color: SCENARIO_COLORS.base }}>Base</th>
              <th className="pb-1 font-normal" style={{ color: SCENARIO_COLORS.bull }}>Bull</th>
            </tr>
          </thead>
          <tbody>
            {goldPrices.map((g) => (
              <tr key={g.year} className="border-t border-neutral-800">
                <td className="py-1 text-left text-neutral-300">{g.year}</td>
                {(['bear', 'base', 'bull'] as const).map((field) => (
                  <td key={field} className="py-1">
                    <input
                      type="number"
                      value={g[field]}
                      onChange={(e) => updateCell(g.year, field, Number(e.target.value))}
                      className="w-20 rounded border border-neutral-700 bg-neutral-800 px-1.5 py-0.5 text-right text-neutral-100 focus:border-amber-500 focus:outline-none"
                    />
                  </td>
                ))}
              </tr>
            ))}
          </tbody>
        </table>
      </div>
    </div>
  );
}
