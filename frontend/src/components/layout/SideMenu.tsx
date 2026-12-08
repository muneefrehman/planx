import Box from '@mui/material/Box';
import MenuContent from './MenuContent';
import logo from '@/assets/logo.svg';

interface SideMenuProps {
  selected: string;
  onSelect: (id: string) => void;
}

export default function SideMenu({ selected, onSelect }: SideMenuProps) {
  return (
    <Box
      component="nav"
      aria-label="Hauptmenü"
      sx={{
        display: { xs: 'none', sm: 'flex' }, // phones use the bottom bar
        flexDirection: 'column',
        alignItems: 'center',
        flexShrink: 0,
        width: 86,
        height: 'calc(100dvh - 30px)',
        m: '15px',
        py: 3,
        position: 'sticky', // stays in place when the page scrolls
        top: 15,
        borderRadius: '15px',
        border: '1px solid',
        borderColor: 'planx.sidebarBorder',
        bgcolor: 'planx.sidebarBg',
      }}
    >
      {/* Logo, colored by the theme through a CSS mask */}
      <Box
        role="img"
        aria-label="PlanX"
        sx={{
          width: 48,
          height: 48,
          flexShrink: 0,
          mb: 6,
          bgcolor: 'planx.logoColor',
          maskImage: `url(${logo})`,
          WebkitMaskImage: `url(${logo})`,
          maskSize: 'contain',
          WebkitMaskSize: 'contain',
          maskRepeat: 'no-repeat',
          WebkitMaskRepeat: 'no-repeat',
          maskPosition: 'center',
          WebkitMaskPosition: 'center',
        }}
      />
      <MenuContent selected={selected} onSelect={onSelect} />
    </Box>
  );
}
