import Box from '@mui/material/Box';
import CircularProgress from '@mui/material/CircularProgress';

/** Shown for a moment after the app starts, while it checks whether someone is logged in. */
export default function AuthLoading() {
  return (
    <Box
      role="status"
      aria-label="Anmeldung wird geprüft"
      sx={{ minHeight: '100dvh', display: 'grid', placeItems: 'center', bgcolor: 'planx.pageBg' }}
    >
      <CircularProgress />
    </Box>
  );
}
