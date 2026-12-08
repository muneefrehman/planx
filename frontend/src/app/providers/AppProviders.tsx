import type {} from '@mui/x-date-pickers/themeAugmentation';
import type { ReactNode } from 'react';
import { CssBaseline } from '@mui/material';
import { LocalizationProvider } from '@mui/x-date-pickers/LocalizationProvider';
import { AdapterDayjs } from '@mui/x-date-pickers/AdapterDayjs';
import { QueryClient, QueryClientProvider } from '@tanstack/react-query';
import dayjs from 'dayjs';
import 'dayjs/locale/de';
import AppTheme from '@/app/theme/AppTheme';
import { datePickersCustomizations } from '@/app/theme/customizations/datePickers';

dayjs.locale('de'); // German dates, weeks start on Monday

const queryClient = new QueryClient({
  defaultOptions: {
    queries: {
      retry: 1,
      refetchOnWindowFocus: false,
    },
  },
});

export function AppProviders({ children }: { children: ReactNode }) {
  return (
    <AppTheme themeComponents={datePickersCustomizations}>
      <CssBaseline enableColorScheme />
      <LocalizationProvider dateAdapter={AdapterDayjs} adapterLocale="de">
        <QueryClientProvider client={queryClient}>{children}</QueryClientProvider>
      </LocalizationProvider>
    </AppTheme>
  );
}
