import { Outlet, useLocation, useNavigate } from 'react-router';
import Box from '@mui/material/Box';
import Stack from '@mui/material/Stack';
import Header from './Header';
import SideMenu from './SideMenu';
import MobileNav, { MOBILE_BAR_HEIGHT } from './MobileNav';
import { getNavIdForPath, getPathForNavId } from './navItems';
import { usePageTitle } from './usePageTitle';

export default function AppLayout() {
  const location = useLocation();
  const navigate = useNavigate();
  const pageTitle = usePageTitle();

  // The highlighted menu item comes from the URL, so it is corrected after a reload or when a link is opened directly.
  const selectedNav = getNavIdForPath(location.pathname);
  const handleSelect = (id: string) => navigate(getPathForNavId(id));

  return (
    <Box sx={{ display: 'flex' }}>
      <title>{`${pageTitle} · PlanX`}</title>
      <SideMenu selected={selectedNav} onSelect={handleSelect} />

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

      <MobileNav selected={selectedNav} onSelect={handleSelect} />
    </Box>
  );
}
