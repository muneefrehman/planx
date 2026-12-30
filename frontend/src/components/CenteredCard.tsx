import type { ReactNode } from 'react';
import Box from '@mui/material/Box';
import Card from '@mui/material/Card';
import Typography from '@mui/material/Typography';

interface CenteredCardProps {
  title: string;
  children: ReactNode;
}

/** A full-screen page with one card in the middle, without menu and header. */
export default function CenteredCard({ title, children }: CenteredCardProps) {
  return (
    <Box
      component="main"
      sx={{
        minHeight: '100dvh',
        display: 'grid',
        placeItems: 'center',
        p: 2,
        bgcolor: 'planx.pageBg',
      }}
    >
      <Card
        variant="outlined"
        sx={{ width: '100%', maxWidth: 460, p: { xs: 2.5, sm: 4 }, borderRadius: '15px' }}
      >
        <Typography
          component="h1"
          variant="h5"
          sx={{ mb: 2, fontWeight: 700, color: 'planx.textPrimary' }}
        >
          {title}
        </Typography>
        {children}
      </Card>
    </Box>
  );
}
