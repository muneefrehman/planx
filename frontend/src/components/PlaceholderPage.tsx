import Box from '@mui/material/Box';
import Typography from '@mui/material/Typography';

// Temporary content for pages that are not built yet.
export function PlaceholderPage() {
  return (
    <Box sx={{ width: '100%', maxWidth: { sm: '100%', md: '1700px' }, py: 2 }}>
      <Typography color="text.secondary">Diese Seite wird gerade entwickelt.</Typography>
    </Box>
  );
}
