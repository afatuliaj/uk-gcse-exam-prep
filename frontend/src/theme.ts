export const colors = {
  bg: '#faf9f6',
  surface: '#ffffff',
  surfaceAlt: '#f5f3ee',
  border: '#ebe8e1',
  divider: '#eeece6',
  text: '#16202e',
  textMuted: '#6b7684',
  // Green primary. `primary` is used behind white text (buttons), so it stays dark
  // enough to read; `green` is the brighter neon used for progress fills.
  primary: '#1f9d4d',
  primaryDark: '#15803d',
  primaryLight: '#22c55e',
  primarySoft: '#e6faed',
  green: '#12d95e',
  greenSoft: '#e6faed',
  red: '#b3160c',
  redSoft: '#fbeae8',
  success: '#1f9d4d',
  successSoft: '#e6faed',
  warning: '#d97706',
  danger: '#b3160c',
  dangerSoft: '#fbeae8',
  track: '#eae7e1',
  white: '#ffffff',
};

// Only titles carry weight; everything else stays regular.
export const weight = { title: '600', normal: '400' } as const;

export const spacing = { xs: 4, sm: 8, md: 12, lg: 16, xl: 24, xxl: 32 };

export const radius = { sm: 8, md: 12, lg: 16, xl: 20, pill: 999 };

export const font = {
  h1: 28,
  h2: 22,
  h3: 18,
  body: 16,
  small: 14,
  tiny: 12,
};
