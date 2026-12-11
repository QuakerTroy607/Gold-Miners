import type { GoldPriceYear } from '../types';

/**
 * Shared gold price deck (US$/oz) used across all companies. Fully editable in the UI.
 *
 * 2025 is the LBMA full-year average (US$3,432). 2026 is a near-complete-year
 * estimate: LBMA quarterly averages of ~$4,873 (Q1), ~$4,506 (Q2), ~$4,262 (Q3)
 * and ~$3,800 assumed for Q4 (spot ~$3,650 on Dec 11, 2026 after the Fed hike).
 * Both years are set equal across scenarios.
 *
 * 2027+ are assumptions, not forecasts from any source: the base case holds
 * near today's spot and settles at $3,500 (the Talisker Bralorne PEA base case);
 * the bull case starts at $4,300 (the PEA "spot" case) and keeps climbing; the
 * bear case falls toward $2,800, around the marginal cost of production.
 * Set your own view before relying on this for real decisions.
 */
export const defaultGoldPriceDeck: GoldPriceYear[] = [
  { year: 2025, bear: 3432, base: 3432, bull: 3432 },
  { year: 2026, bear: 4360, base: 4360, bull: 4360 },
  { year: 2027, bear: 3100, base: 3600, bull: 4300 },
  { year: 2028, bear: 2900, base: 3600, bull: 4500 },
  { year: 2029, bear: 2800, base: 3550, bull: 4700 },
  { year: 2030, bear: 2800, base: 3500, bull: 4800 },
  { year: 2031, bear: 2800, base: 3500, bull: 4900 },
  { year: 2032, bear: 2800, base: 3500, bull: 5000 },
  { year: 2033, bear: 2800, base: 3500, bull: 5000 },
];
