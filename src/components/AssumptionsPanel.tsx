import type { CompanyInputs } from '../types';

interface Props {
  inputs: CompanyInputs;
  onChange: (next: CompanyInputs) => void;
}

function Field({
  label,
  value,
  onChange,
  step,
}: {
  label: string;
  value: number;
  onChange: (v: number) => void;
  step?: number;
}) {
  return (
    <label className="flex flex-col gap-1">
      <span className="text-xs text-neutral-500">{label}</span>
      <input
        type="number"
        step={step ?? 1}
        value={value}
        onChange={(e) => onChange(Number(e.target.value))}
        className="rounded border border-neutral-700 bg-neutral-800 px-2 py-1 text-sm text-neutral-100 focus:border-amber-500 focus:outline-none"
      />
    </label>
  );
}

export function AssumptionsPanel({ inputs, onChange }: Props) {
  return (
    <div className="rounded-xl border border-neutral-800 bg-neutral-900/60 p-4">
      <h3 className="text-sm font-semibold text-neutral-200">Share count, balance sheet & capital allocation</h3>

      <div className="mt-3 grid grid-cols-2 gap-3 sm:grid-cols-3">
        <Field
          label="Share price ($)"
          value={inputs.market.sharePrice}
          step={0.01}
          onChange={(v) => onChange({ ...inputs, market: { ...inputs.market, sharePrice: v } })}
        />
        <Field
          label="Basic shares o/s"
          value={inputs.shares.basicSharesOutstanding}
          onChange={(v) =>
            onChange({ ...inputs, shares: { ...inputs.shares, basicSharesOutstanding: v } })
          }
        />
        <Field
          label="RSUs / PSUs"
          value={inputs.shares.restrictedShareUnits}
          onChange={(v) =>
            onChange({ ...inputs, shares: { ...inputs.shares, restrictedShareUnits: v } })
          }
        />
        <Field
          label="Options outstanding"
          value={inputs.shares.options[0]?.count ?? 0}
          onChange={(v) =>
            onChange({
              ...inputs,
              shares: {
                ...inputs.shares,
                options: [{ count: v, strikePrice: inputs.shares.options[0]?.strikePrice ?? 0 }],
              },
            })
          }
        />
        <Field
          label="Options wtd-avg strike ($)"
          value={inputs.shares.options[0]?.strikePrice ?? 0}
          step={0.01}
          onChange={(v) =>
            onChange({
              ...inputs,
              shares: {
                ...inputs.shares,
                options: [{ count: inputs.shares.options[0]?.count ?? 0, strikePrice: v }],
              },
            })
          }
        />
        <Field
          label="Cash & equivalents ($)"
          value={inputs.balanceSheet.cashAndEquivalents}
          onChange={(v) =>
            onChange({ ...inputs, balanceSheet: { ...inputs.balanceSheet, cashAndEquivalents: v } })
          }
        />
        <Field
          label="Total debt ($)"
          value={inputs.balanceSheet.totalDebt}
          onChange={(v) => onChange({ ...inputs, balanceSheet: { ...inputs.balanceSheet, totalDebt: v } })}
        />
        <Field
          label="Streaming obligations ($)"
          value={inputs.balanceSheet.streamingObligations}
          onChange={(v) =>
            onChange({ ...inputs, balanceSheet: { ...inputs.balanceSheet, streamingObligations: v } })
          }
        />
        <Field
          label="Effective tax rate (%)"
          value={inputs.capitalAllocation.effectiveTaxRatePct}
          step={0.5}
          onChange={(v) =>
            onChange({ ...inputs, capitalAllocation: { ...inputs.capitalAllocation, effectiveTaxRatePct: v } })
          }
        />
        <Field
          label="Dividend / share ($)"
          value={inputs.capitalAllocation.dividendPerShare}
          step={0.01}
          onChange={(v) =>
            onChange({ ...inputs, capitalAllocation: { ...inputs.capitalAllocation, dividendPerShare: v } })
          }
        />
        <Field
          label="Buyback % of residual FCF"
          value={inputs.capitalAllocation.buybackPayoutOfResidualFcfPct}
          step={1}
          onChange={(v) =>
            onChange({
              ...inputs,
              capitalAllocation: { ...inputs.capitalAllocation, buybackPayoutOfResidualFcfPct: v },
            })
          }
        />
        <Field
          label="Minimum cash buffer ($)"
          value={inputs.capitalAllocation.minCashBuffer}
          onChange={(v) =>
            onChange({ ...inputs, capitalAllocation: { ...inputs.capitalAllocation, minCashBuffer: v } })
          }
        />
      </div>
    </div>
  );
}
