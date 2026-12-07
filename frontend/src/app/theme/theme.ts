import { createTheme } from '@mui/material/styles';
import { deDE } from '@mui/material/locale';

export const theme = createTheme(
  {
    cssVariables: {
      colorSchemeSelector: 'class',
    },
    colorSchemes: {
      light: true,
      dark: true,
    },
    shape: {
      borderRadius: 8,
    },
  },
  deDE,
);
