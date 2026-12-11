export function formatUsd(value: number, opts: { compact?: boolean } = {}): string {
  if (opts.compact) {
    return new Intl.NumberFormat('en-US', {
      style: 'currency',
      currency: 'USD',
      notation: 'compact',
      maximumFractionDigits: 1,
    }).format(value);
  }
  return new Intl.NumberFormat('en-US', {
    style: 'currency',
    currency: 'USD',
    maximumFractionDigits: 0,
  }).format(value);
}

export function formatUsdPerShare(value: number): string {
  return new Intl.NumberFormat('en-US', {
    style: 'currency',
    currency: 'USD',
    maximumFractionDigits: 2,
  }).format(value);
}

export function formatOz(value: number): string {
  return `${new Intl.NumberFormat('en-US', { maximumFractionDigits: 1, notation: 'compact' }).format(value)} oz`;
}

export function formatNumber(value: number): string {
  return new Intl.NumberFormat('en-US').format(Math.round(value));
}

export function formatCompactNumber(value: number): string {
  return new Intl.NumberFormat('en-US', { notation: 'compact', maximumFractionDigits: 1 }).format(value);
}

export function formatPct(value: number, decimals = 1): string {
  return `${value.toFixed(decimals)}%`;
}

export function formatYears(value: number): string {
  return `${value.toFixed(1)} yrs`;
}

export function currencyPrefix(currency: 'USD' | 'CAD' = 'USD'): string {
  return currency === 'CAD' ? 'C$' : 'US$';
}

/** e.g. 15_100_000 → "$15.1M", -1_900_000 → "-$1.9M" (prefix defaults to "$"). */
export function formatMillions(value: number, prefix = '$', decimals = 1): string {
  const sign = value < 0 ? '-' : '';
  return `${sign}${prefix}${fixedWithCommas(Math.abs(value) / 1e6, decimals)}M`;
}

/** Share count in millions, e.g. 254_183_507 → "254.2M". */
export function formatSharesMillions(value: number): string {
  return `${fixedWithCommas(value / 1e6, 1)}M`;
}

function fixedWithCommas(value: number, decimals: number): string {
  return new Intl.NumberFormat('en-US', {
    minimumFractionDigits: decimals,
    maximumFractionDigits: decimals,
  }).format(value);
}
