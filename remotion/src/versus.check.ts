// Compile-time check: a stat card can carry bars. `npm run typecheck` fails if the type is missing.
import type {StatProps} from './types';

export const sampleVersus: StatProps = {
  value: '$97 vs $147',
  label: 'Monthly plan',
  source: 'vendor pricing pages, read 2026-12-07',
  bars: [
    {label: 'GoHighLevel', value: 97, display: '$97', win: true},
    {label: 'ClickFunnels', value: 147, display: '$147', win: false},
  ],
};
