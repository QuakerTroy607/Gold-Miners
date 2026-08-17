import type { CompanyInputs } from '../types';

interface Props {
  companies: CompanyInputs[];
  selectedId: string;
  onSelect: (id: string) => void;
  onReset: () => void;
}

export function CompanySelector({ companies, selectedId, onSelect, onReset }: Props) {
  return (
    <div className="flex flex-wrap items-center gap-2">
      {companies.map((c) => {
        const active = c.id === selectedId;
        return (
          <button
            key={c.id}
            type="button"
            onClick={() => onSelect(c.id)}
            className={`rounded-full px-4 py-1.5 text-sm font-medium transition-colors ${
              active
                ? 'bg-amber-500 text-amber-950'
                : 'bg-neutral-800 text-neutral-300 hover:bg-neutral-700'
            }`}
          >
            {c.ticker}
            <span className="ml-1.5 hidden font-normal opacity-70 sm:inline">{c.name}</span>
          </button>
        );
      })}
      <button
        type="button"
        onClick={onReset}
        className="ml-2 rounded-full border border-neutral-700 px-3 py-1.5 text-xs text-neutral-400 hover:border-neutral-500 hover:text-neutral-200"
      >
        Reset edits
      </button>
    </div>
  );
}
