import type { GoldPriceYear } from '../types';

/**
 * Shared gold price deck used across all companies. Fully editable in the UI.
 * ILLUSTRATIVE PLACEHOLDER — set your own base/bull/bear view before relying
 * on this for real decisions. Base case here assumes a modest reversion from
 * elevated spot; bull assumes continued momentum; bear assumes a sharper
 * pullback toward the marginal cost of production.
 */
export const defaultGoldPriceDeck: GoldPriceYear[] = [
  { year: 2026, bear: 2100, base: 2500, bull: 2900 },
  { year: 2027, bear: 1950, base: 2450, bull: 3000 },
  { year: 2028, bear: 1850, base: 2400, bull: 3100 },
  { year: 2029, bear: 1800, base: 2350, bull: 3150 },
  { year: 2030, bear: 1800, base: 2300, bull: 3200 },
];
