import { Box, Button, Typography } from '@mui/material';
import { useColorScheme } from '@mui/material/styles';

export function HomePage() {
  const { mode, setMode } = useColorScheme();

  return (
    <Box sx={{ p: 4 }}>
      <Typography variant="h4">Willkommen bei PlanX</Typography>
      <Typography sx={{ mb: 2 }}>Das Frontend läuft.</Typography>
      <Button variant="contained" onClick={() => setMode(mode === 'dark' ? 'light' : 'dark')}>
        Hell/Dunkel wechseln
      </Button>
    </Box>
  );
}
