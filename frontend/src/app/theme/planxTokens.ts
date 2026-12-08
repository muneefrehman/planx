import type {} from '@mui/material/styles';

export type EventColor =
  'green' | 'teal' | 'olive' | 'blue' | 'plum' | 'magenta' | 'red' | 'lavender';

export interface PlanxPalette {
  pageBg: string;
  sidebarBg: string;
  sidebarBorder: string;
  cardGradient: string;
  cardBorder: string;
  iconBoxBg: string;
  iconBoxShadow: string;
  pillBg: string;
  pillBorder: string;
  pillHighlight: string;
  inputBg: string;
  inputBorder: string;
  switchActiveBg: string;
  switchActiveBorder: string;
  switchActiveText: string;
  panelBg: string;
  panelBorder: string;
  gridLine: string;
  textPrimary: string;
  textSecondary: string;
  todayBg: string;
  todayText: string;
  events: Record<EventColor, { bg: string; text: string }>;
  navSelectedBg: string;
  navHoverBg: string;
  navDivider: string;
  logoColor: string;
  signInPageBg: string;
  signInFrameBg: string;
  signInFrameBorder: string;
  signInFrameShadow: string;
  signInPhotoOverlay: string;
  signInPhotoLogo: string;
}

// Tell TypeScript that MUI's palette now has a `planx` section
declare module '@mui/material/styles' {
  interface Palette {
    planx: PlanxPalette;
  }
  interface PaletteOptions {
    planx?: PlanxPalette;
  }
}

// Dark mode
export const planxDark: PlanxPalette = {
  pageBg: '#080808',
  sidebarBg: '#0A0A0A',
  sidebarBorder: '#666666',
  cardGradient: 'linear-gradient(90deg, #080808 15%, #111111 100%)',
  cardBorder: '#2C2C2C',
  iconBoxBg: '#151515',
  iconBoxShadow: '0 0 5px 1px rgba(63, 63, 63, 0.25)',
  pillBg: 'rgba(217, 217, 217, 0.2)',
  pillBorder: 'rgba(255, 255, 255, 0.18)',
  pillHighlight: 'inset 1px 1px 0 rgba(255, 255, 255, 0.25), inset -1px -1px 0 rgba(0, 0, 0, 0.25)',
  inputBg: '#070707',
  inputBorder: '#7C7C7C',
  switchActiveBg: 'linear-gradient(180deg, #D9D9D9 0%, #000000 100%)',
  switchActiveBorder: '#7C7C7C',
  switchActiveText: '#0A0A0A',
  panelBg: '#0B0B0B',
  panelBorder: '#2C2C2C',
  gridLine: '#1E1E1E',
  textPrimary: '#D9D9D9',
  textSecondary: '#8C8C8C',
  todayBg: '#4A1418',
  todayText: '#FF5A5F',
  events: {
    green: { bg: '#5E7F3A', text: '#FFFFFF' },
    teal: { bg: '#3A8466', text: '#FFFFFF' },
    olive: { bg: '#857A2A', text: '#FFFFFF' },
    blue: { bg: '#33739F', text: '#FFFFFF' },
    plum: { bg: '#4D1450', text: '#FFFFFF' },
    magenta: { bg: '#A04478', text: '#FFFFFF' },
    red: { bg: '#8B1C16', text: '#FFFFFF' },
    lavender: { bg: '#8B76A8', text: '#FFFFFF' },
  },
  navSelectedBg: '#262626B2',
  navHoverBg: 'rgba(255, 255, 255, 0.05)',
  navDivider: '#FFFFFF',
  logoColor: '#FFFFFF',
  signInPageBg: 'radial-gradient(circle at 50% 45%, #1A1A1A 0%, #080808 65%)',
  signInFrameBg: '#0A0A0A',
  signInFrameBorder: '#2C2C2C',
  signInFrameShadow: '0 0 40px 4px rgba(217, 217, 217, 0.08)',
  signInPhotoOverlay: 'linear-gradient(180deg, rgba(0, 0, 0, 0.6) 0%, rgba(0, 0, 0, 0) 45%)',
  signInPhotoLogo: '#FFFFFF',
};

// Light mode
export const planxLight: PlanxPalette = {
  pageBg: '#F3F4F6',
  sidebarBg: '#FFFFFF',
  sidebarBorder: '#D0D5DD',
  cardGradient: 'linear-gradient(90deg, #FFFFFF 15%, #F7F8FA 100%)',
  cardBorder: '#E4E7EC',
  iconBoxBg: '#F3F4F6',
  iconBoxShadow: '0 1px 4px 1px rgba(16, 24, 40, 0.08)',
  pillBg: 'rgba(16, 24, 40, 0.06)',
  pillBorder: 'rgba(16, 24, 40, 0.12)',
  pillHighlight: 'inset 1px 1px 0 rgba(255, 255, 255, 0.9)',
  inputBg: '#FFFFFF',
  inputBorder: '#C4C9D2',
  switchActiveBg: 'linear-gradient(180deg, #FFFFFF 0%, #D0D5DD 100%)',
  switchActiveBorder: '#C4C9D2',
  switchActiveText: '#16181D',
  panelBg: '#FFFFFF',
  panelBorder: '#E4E7EC',
  gridLine: '#EEF0F3',
  textPrimary: '#16181D',
  textSecondary: '#5E6470',
  todayBg: '#FDE7E9',
  todayText: '#D92D3A',
  events: {
    green: { bg: '#E3EED5', text: '#3D5A1E' },
    teal: { bg: '#D5EDE3', text: '#1F5C45' },
    olive: { bg: '#F0EBC9', text: '#5E5414' },
    blue: { bg: '#D6E6F3', text: '#1F4F75' },
    plum: { bg: '#ECD9EE', text: '#5A1A61' },
    magenta: { bg: '#F6DCEA', text: '#86305F' },
    red: { bg: '#F8DAD8', text: '#8B1C16' },
    lavender: { bg: '#E6E0F2', text: '#4E3D73' },
  },
  navSelectedBg: 'rgba(16, 24, 40, 0.08)',
  navHoverBg: 'rgba(16, 24, 40, 0.05)',
  navDivider: '#16181D',
  logoColor: '#16181D',
  signInPageBg: 'radial-gradient(circle at 50% 45%, #FFFFFF 0%, #F3F4F6 65%)',
  signInFrameBg: '#FFFFFF',
  signInFrameBorder: '#E4E7EC',
  signInFrameShadow: '0 12px 40px rgba(16, 24, 40, 0.10)',
  signInPhotoOverlay: 'linear-gradient(180deg, rgba(0, 0, 0, 0.6) 0%, rgba(0, 0, 0, 0) 45%)',
  signInPhotoLogo: '#FFFFFF',
};
