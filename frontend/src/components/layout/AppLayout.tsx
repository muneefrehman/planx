import { useState } from 'react';
import { Outlet } from 'react-router';
import Box from '@mui/material/Box';
import Stack from '@mui/material/Stack';
import Header from './Header';
import SideMenu from './SideMenu';
import MobileNav, { MOBILE_BAR_HEIGHT } from './MobileNav';

export default function AppLayout() {
  // Shared by the side menu and the bottom bar (later: comes from the URL)
  const [selectedNav, setSelectedNav] = useState('home');

  return (
    <Box sx={{ display: 'flex' }}>
      <title>PlanX</title>
      <SideMenu selected={selectedNav} onSelect={setSelectedNav} />

      {/* Main content: the current page is rendered here */}
      <Box
        component="main"
        sx={{
          flexGrow: 1,
          minWidth: 0,
          bgcolor: 'planx.pageBg',
          overflow: 'auto',
        }}
      >
        <Stack
          spacing={2}
          sx={{
            alignItems: 'center',
            mx: { xs: 2, sm: 3 },
            // Phones: start below the fixed top bar
            pt: {
              xs: `calc(${MOBILE_BAR_HEIGHT + 16}px + env(safe-area-inset-top))`,
              sm: 0,
            },
            pb: { xs: 4, sm: 5 },
          }}
        >
          <Header />
          <Outlet />
        </Stack>
      </Box>

      <MobileNav selected={selectedNav} onSelect={setSelectedNav} />
    </Box>
  );
}
