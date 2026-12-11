import type { GoldPriceScenarioName } from '../types';

const SCENARIOS: { key: GoldPriceScenarioName; label: string; activeClass: string }[] = [
  { key: 'bear', label: 'Bear', activeClass: 'bg-red-500 text-red-950' },
  { key: 'base', label: 'Base', activeClass: 'bg-blue-500 text-blue-950' },
  { key: 'bull', label: 'Bull', activeClass: 'bg-green-500 text-green-950' },
];

interface Props {
  scenario: GoldPriceScenarioName;
  onChange: (s: GoldPriceScenarioName) => void;
}

export function ScenarioToggle({ scenario, onChange }: Props) {
  return (
    <div className="flex gap-1">
      {SCENARIOS.map((s) => (
        <button
          key={s.key}
          type="button"
          onClick={() => onChange(s.key)}
          className={`rounded-full px-3 py-1 text-xs font-medium ${
            scenario === s.key ? s.activeClass : 'bg-neutral-800 text-neutral-400 hover:bg-neutral-700'
          }`}
        >
          {s.label}
        </button>
      ))}
    </div>
  );
}
