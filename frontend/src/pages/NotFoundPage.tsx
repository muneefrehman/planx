import { Box, Button, Typography } from '@mui/material';
import { Link } from 'react-router';

export function NotFoundPage() {
  return (
    <Box sx={{ p: 4 }}>
      <Typography variant="h4" sx={{ mb: 2 }}>
        Seite nicht gefunden
      </Typography>
      <Button component={Link} to="/">
        Zur Startseite
      </Button>
    </Box>
  );
}
