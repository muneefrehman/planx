import Box from '@mui/material/Box';
import CircularProgress from '@mui/material/CircularProgress';

/** @param label what is loading, for screen readers */
export default function LoadingIndicator({ label }: { label: string }) {
  return (
    <Box role="status" aria-label={label} sx={{ display: 'grid', placeItems: 'center', py: 4 }}>
      <CircularProgress />
    </Box>
  );
}
