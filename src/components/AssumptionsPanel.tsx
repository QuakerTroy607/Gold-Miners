import type { CompanyInputs } from '../types';
import { currencyPrefix } from '../lib/format';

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
  const currency = inputs.market.currency ?? 'USD';
  const ccy = currencyPrefix(currency);
  return (
    <div className="rounded-xl border border-neutral-800 bg-neutral-900/60 p-4">
      <h3 className="text-sm font-semibold text-neutral-200">Share count, balance sheet & capital allocation</h3>

      <div className="mt-3 grid grid-cols-2 gap-3 sm:grid-cols-3">
        <Field
          label={`Share price (${ccy})`}
          value={inputs.market.sharePrice}
          step={0.01}
          onChange={(v) => onChange({ ...inputs, market: { ...inputs.market, sharePrice: v } })}
        />
        {currency !== 'USD' && (
          <Field
            label={`FX (${ccy} per US$1)`}
            value={inputs.market.fxPerUsd ?? 1}
            step={0.01}
            onChange={(v) => onChange({ ...inputs, market: { ...inputs.market, fxPerUsd: v } })}
          />
        )}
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
          label={inputs.shares.options.length > 1 ? 'Options (1st tranche)' : 'Options outstanding'}
          value={inputs.shares.options[0]?.count ?? 0}
          onChange={(v) =>
            onChange({
              ...inputs,
              shares: {
                ...inputs.shares,
                options: [
                  { count: v, strikePrice: inputs.shares.options[0]?.strikePrice ?? 0 },
                  ...inputs.shares.options.slice(1),
                ],
              },
            })
          }
        />
        <Field
          label={`Options wtd-avg strike (${ccy})`}
          value={inputs.shares.options[0]?.strikePrice ?? 0}
          step={0.01}
          onChange={(v) =>
            onChange({
              ...inputs,
              shares: {
                ...inputs.shares,
                options: [
                  { count: inputs.shares.options[0]?.count ?? 0, strikePrice: v },
                  ...inputs.shares.options.slice(1),
                ],
              },
            })
          }
        />
        <Field
          label="Cash & equivalents (US$)"
          value={inputs.balanceSheet.cashAndEquivalents}
          onChange={(v) =>
            onChange({ ...inputs, balanceSheet: { ...inputs.balanceSheet, cashAndEquivalents: v } })
          }
        />
        <Field
          label="Total debt (US$)"
          value={inputs.balanceSheet.totalDebt}
          onChange={(v) => onChange({ ...inputs, balanceSheet: { ...inputs.balanceSheet, totalDebt: v } })}
        />
        <Field
          label="Streaming obligations (US$)"
          value={inputs.balanceSheet.streamingObligations}
          onChange={(v) =>
            onChange({ ...inputs, balanceSheet: { ...inputs.balanceSheet, streamingObligations: v } })
          }
        />
        <Field
          label="Default tax rate (%)"
          value={inputs.capitalAllocation.effectiveTaxRatePct}
          step={0.5}
          onChange={(v) =>
            onChange({ ...inputs, capitalAllocation: { ...inputs.capitalAllocation, effectiveTaxRatePct: v } })
          }
        />
        <Field
          label={`Dividend / share (${ccy})`}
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
          label="Minimum cash buffer (US$)"
          value={inputs.capitalAllocation.minCashBuffer}
          onChange={(v) =>
            onChange({ ...inputs, capitalAllocation: { ...inputs.capitalAllocation, minCashBuffer: v } })
          }
        />
      </div>
    </div>
  );
}
