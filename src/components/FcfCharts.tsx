import type { ReactNode } from 'react';
import {
  Bar,
  BarChart,
  CartesianGrid,
  Legend,
  Line,
  LineChart,
  ResponsiveContainer,
  Tooltip,
  XAxis,
  YAxis,
} from 'recharts';
import type { GoldPriceScenarioName, ValuationResult, YearResult } from '../types';
import { formatCompactNumber } from '../lib/format';

interface Props {
  result: ValuationResult;
}

const SCENARIO_COLORS: Record<GoldPriceScenarioName, string> = {
  bear: '#f87171',
  base: '#60a5fa',
  bull: '#4ade80',
};

const SCENARIOS: GoldPriceScenarioName[] = ['bear', 'base', 'bull'];

function mergeByYear(result: ValuationResult, key: keyof YearResult) {
  const years = result.years.base.map((y) => y.year);
  return years.map((year, idx) => {
    const row: Record<string, number> = { year };
    for (const scenario of SCENARIOS) {
      row[scenario] = result.years[scenario][idx][key] as number;
    }
    return row;
  });
}

function ChartCard({ title, children }: { title: string; children: ReactNode }) {
  return (
    <div className="rounded-xl border border-neutral-800 bg-neutral-900/60 p-4">
      <h3 className="text-sm font-semibold text-neutral-200">{title}</h3>
      <div className="mt-3 h-56 w-full">{children}</div>
    </div>
  );
}

const tooltipStyle = { background: '#18181b', border: '1px solid #3f3f46', fontSize: 12 };

export function FcfCharts({ result }: Props) {
  const fcfYieldData = mergeByYear(result, 'fcfYieldPct');
  const fcfPerShareData = mergeByYear(result, 'fcfPerShare');
  const sharesData = mergeByYear(result, 'sharesOutstandingEndOfYear');

  return (
    <div className="grid grid-cols-1 gap-4 lg:grid-cols-3">
      <ChartCard title="FCF yield by scenario (%)">
        <ResponsiveContainer width="100%" height="100%">
          <BarChart data={fcfYieldData} margin={{ top: 4, right: 8, left: -16, bottom: 0 }}>
            <CartesianGrid strokeDasharray="3 3" stroke="#27272a" />
            <XAxis dataKey="year" stroke="#71717a" fontSize={12} />
            <YAxis stroke="#71717a" fontSize={12} unit="%" />
            <Tooltip contentStyle={tooltipStyle} formatter={(v) => `${Number(v).toFixed(1)}%`} />
            <Legend wrapperStyle={{ fontSize: 12 }} />
            {SCENARIOS.map((s) => (
              <Bar key={s} dataKey={s} fill={SCENARIO_COLORS[s]} name={s} />
            ))}
          </BarChart>
        </ResponsiveContainer>
      </ChartCard>

      <ChartCard title="FCF per share by scenario ($)">
        <ResponsiveContainer width="100%" height="100%">
          <BarChart data={fcfPerShareData} margin={{ top: 4, right: 8, left: -16, bottom: 0 }}>
            <CartesianGrid strokeDasharray="3 3" stroke="#27272a" />
            <XAxis dataKey="year" stroke="#71717a" fontSize={12} />
            <YAxis stroke="#71717a" fontSize={12} />
            <Tooltip contentStyle={tooltipStyle} formatter={(v) => `$${Number(v).toFixed(2)}`} />
            <Legend wrapperStyle={{ fontSize: 12 }} />
            {SCENARIOS.map((s) => (
              <Bar key={s} dataKey={s} fill={SCENARIO_COLORS[s]} name={s} />
            ))}
          </BarChart>
        </ResponsiveContainer>
      </ChartCard>

      <ChartCard title="Fully diluted shares o/s — buyback effect">
        <ResponsiveContainer width="100%" height="100%">
          <LineChart data={sharesData} margin={{ top: 4, right: 8, left: 0, bottom: 0 }}>
            <CartesianGrid strokeDasharray="3 3" stroke="#27272a" />
            <XAxis dataKey="year" stroke="#71717a" fontSize={12} />
            <YAxis
              stroke="#71717a"
              fontSize={12}
              domain={['auto', 'auto']}
              tickFormatter={(v) => formatCompactNumber(Number(v))}
              width={48}
            />
            <Tooltip contentStyle={tooltipStyle} formatter={(v) => Math.round(Number(v)).toLocaleString()} />
            <Legend wrapperStyle={{ fontSize: 12 }} />
            {SCENARIOS.map((s) => (
              <Line key={s} type="monotone" dataKey={s} stroke={SCENARIO_COLORS[s]} strokeWidth={2} dot={false} name={s} />
            ))}
          </LineChart>
        </ResponsiveContainer>
      </ChartCard>
    </div>
  );
}
