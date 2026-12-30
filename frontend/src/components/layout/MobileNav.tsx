import { useAuth } from '@/features/auth';
import { useState } from 'react';
import Box from '@mui/material/Box';
import ButtonBase from '@mui/material/ButtonBase';
import Drawer from '@mui/material/Drawer';
import Typography from '@mui/material/Typography';
import MenuRoundedIcon from '@mui/icons-material/MenuRounded';
import CloseRoundedIcon from '@mui/icons-material/CloseRounded';
import { mainItems, superAdminItems, bottomItems } from './navItems';
import type { NavItemData } from './navItems';
import ColorModeSwitch from '@/app/theme/ColorModeSwitch';
import logo from '@/assets/logo.svg';
import ProfileMenu from './ProfileMenu';

export const MOBILE_BAR_HEIGHT = 56;

const size = {
  drawerWidth: 280,
  icon: 22,
  itemHeight: 48,
  barLogo: 32,
  drawerLogo: 40,
  button: 44,
};

// Colors the logo through a CSS mask (color comes from bgcolor)
const logoMask = {
  bgcolor: 'planx.logoColor',
  maskImage: `url(${logo})`,
  WebkitMaskImage: `url(${logo})`,
  maskSize: 'contain',
  WebkitMaskSize: 'contain',
  maskRepeat: 'no-repeat',
  WebkitMaskRepeat: 'no-repeat',
  maskPosition: 'center',
  WebkitMaskPosition: 'center',
};

interface DrawerItemProps {
  item: NavItemData;
  selected: boolean;
  onClick: () => void;
}

function DrawerItem({ item, selected, onClick }: DrawerItemProps) {
  return (
    <ButtonBase
      onClick={onClick}
      aria-current={selected ? 'page' : undefined}
      sx={{
        width: '100%',
        height: size.itemHeight,
        flexShrink: 0,
        justifyContent: 'flex-start',
        gap: 2,
        px: 1.5,
        borderRadius: '10px',
        fontFamily: 'inherit',
        fontSize: 15,
        color: 'planx.textPrimary',
        bgcolor: selected ? 'planx.navSelectedBg' : 'transparent',
        transition: 'background-color 0.15s',
        '&:hover': {
          bgcolor: selected ? 'planx.navSelectedBg' : 'planx.navHoverBg',
        },
        '& svg': { fontSize: size.icon },
      }}
    >
      {item.icon}
      {item.label}
    </ButtonBase>
  );
}

interface MobileNavProps {
  selected: string;
  onSelect: (id: string) => void;
}

export default function MobileNav({ selected, onSelect }: MobileNavProps) {
  const { user } = useAuth();
  const [open, setOpen] = useState(false);

  const select = (id: string) => {
    onSelect(id);
    setOpen(false);
  };

  const renderItems = (items: NavItemData[]) =>
    items.map((item) => (
      <DrawerItem
        key={item.id}
        item={item}
        selected={selected === item.id}
        onClick={() => select(item.id)}
      />
    ));

  return (
    <>
      {/* Top bar (phones only) */}
      <Box
        sx={{
          display: { xs: 'flex', sm: 'none' },
          position: 'fixed',
          top: 0,
          left: 0,
          right: 0,
          zIndex: 'appBar',
          height: `calc(${MOBILE_BAR_HEIGHT}px + env(safe-area-inset-top))`,
          pt: 'env(safe-area-inset-top)', // room for the iPhone's notch/status bar
          px: 1,
          gap: 1,
          alignItems: 'center',
          bgcolor: 'planx.pageBg',
          borderBottom: '1px solid',
          borderColor: 'planx.cardBorder',
        }}
      >
        <ButtonBase
          onClick={() => setOpen(true)}
          aria-label="Menü öffnen"
          aria-haspopup="dialog"
          aria-expanded={open}
          sx={{
            width: size.button,
            height: size.button,
            borderRadius: '10px',
            color: 'planx.textPrimary',
            '& svg': { fontSize: 26 },
          }}
        >
          <MenuRoundedIcon />
        </ButtonBase>
        <Box
          role="img"
          aria-label="PlanX"
          sx={{ width: size.barLogo, height: size.barLogo, ...logoMask }}
        />
        {/* Pushes the avatar to the right */}
        <Box sx={{ flexGrow: 1 }} />
        <ProfileMenu />
      </Box>

      {/* Drawer from the left */}
      <Drawer
        anchor="left"
        open={open}
        onClose={() => setOpen(false)}
        slotProps={{
          paper: {
            sx: {
              width: size.drawerWidth,
              maxWidth: '85vw',
              borderTopRightRadius: '20px',
              borderBottomRightRadius: '20px',
              border: '1px solid',
              borderLeft: 'none',
              borderColor: 'planx.sidebarBorder',
              bgcolor: 'planx.sidebarBg',
              backgroundImage: 'none',
              px: 2,
              pt: 'calc(16px + env(safe-area-inset-top))',
              pb: 'calc(16px + env(safe-area-inset-bottom))',
            },
          },
        }}
      >
        <Box
          component="nav"
          aria-label="Hauptmenü"
          sx={{
            display: 'flex',
            flexDirection: 'column',
            flexGrow: 1,
            gap: 0.5,
          }}
        >
          {/* Logo and close button */}
          <Box
            sx={{
              display: 'flex',
              alignItems: 'center',
              justifyContent: 'space-between',
              mb: 2,
            }}
          >
            <Box
              role="img"
              aria-label="PlanX"
              sx={{
                width: size.drawerLogo,
                height: size.drawerLogo,
                ml: 1,
                ...logoMask,
              }}
            />
            <ButtonBase
              onClick={() => setOpen(false)}
              aria-label="Menü schließen"
              sx={{
                width: size.button,
                height: size.button,
                borderRadius: '10px',
                color: 'planx.textPrimary',
                '& svg': { fontSize: 24 },
              }}
            >
              <CloseRoundedIcon />
            </ButtonBase>
          </Box>

          {renderItems(mainItems)}
          <Box role="separator" sx={{ height: '1px', bgcolor: 'planx.cardBorder', my: 1 }} />
          {user?.superAdmin && renderItems(superAdminItems)}
          {renderItems(bottomItems)}

          {/* Pushes the D / L switch to the bottom */}
          <Box sx={{ flexGrow: 1 }} />

          <Box
            sx={{
              display: 'flex',
              alignItems: 'center',
              justifyContent: 'space-between',
              mt: 2,
              pt: 2,
              px: 1,
              borderTop: '1px solid',
              borderColor: 'planx.cardBorder',
            }}
          >
            <Typography sx={{ fontSize: 14, color: 'planx.textSecondary' }}>Darstellung</Typography>
            <ColorModeSwitch />
          </Box>
        </Box>
      </Drawer>
    </>
  );
}
