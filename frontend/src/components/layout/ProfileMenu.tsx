import { useState } from 'react';
import { useLocation, useNavigate } from 'react-router';
import Box from '@mui/material/Box';
import Typography from '@mui/material/Typography';
import ButtonBase from '@mui/material/ButtonBase';
import Avatar from '@mui/material/Avatar';
import Menu from '@mui/material/Menu';
import MenuItem from '@mui/material/MenuItem';
import ListItemIcon from '@mui/material/ListItemIcon';
import Divider from '@mui/material/Divider';
import PersonRoundedIcon from '@mui/icons-material/PersonRounded';
import KeyboardArrowDownRoundedIcon from '@mui/icons-material/KeyboardArrowDownRounded';
import SettingsRoundedIcon from '@mui/icons-material/SettingsRounded';
import InfoOutlinedIcon from '@mui/icons-material/InfoOutlined';
import LogoutRoundedIcon from '@mui/icons-material/LogoutRounded';
import SwapHorizRoundedIcon from '@mui/icons-material/SwapHorizRounded';
import GroupRoundedIcon from '@mui/icons-material/GroupRounded';
import { paths } from '@/app/paths';
import { roleLabels, useAuth } from '@/features/auth';

const circleSize = 39;

export default function ProfileMenu() {
  const { user, organization, organizations, signOut } = useAuth();
  const navigate = useNavigate();
  const location = useLocation();
  const [menuAnchor, setMenuAnchor] = useState<HTMLElement | null>(null);
  const menuOpen = Boolean(menuAnchor);
  const closeMenu = () => setMenuAnchor(null);

  // Close the menu, then open the page
  const goTo = (path: string) => {
    closeMenu();
    navigate(path);
  };

  // Open the picker and come back to this page after switching
  const switchOrganization = () => {
    closeMenu();
    navigate(paths.selectOrganization, { state: { from: location } });
  };

  return (
    <>
      <ButtonBase
        aria-label="Profilmenü öffnen"
        aria-haspopup="menu"
        aria-expanded={menuOpen}
        onClick={(event) => setMenuAnchor(event.currentTarget)}
        sx={{ gap: 0.75, borderRadius: 999, pr: 0.5 }}
      >
        {/* Desktop only: which organization am I working in? */}
        {organization && (
          <Box sx={{ display: { xs: 'none', md: 'block' }, textAlign: 'right', mr: 0.5 }}>
            <Typography
              noWrap
              sx={{ fontSize: 13, fontWeight: 600, color: 'planx.textPrimary', maxWidth: 220 }}
            >
              {organization.name}
            </Typography>
            <Typography sx={{ fontSize: 12, color: 'planx.textSecondary' }}>
              {roleLabels[organization.role]}
            </Typography>
          </Box>
        )}
        <Avatar
          sx={{
            width: circleSize,
            height: circleSize,
            bgcolor: 'planx.textPrimary',
            color: 'planx.pageBg',
          }}
        >
          <PersonRoundedIcon sx={{ fontSize: 26 }} />
        </Avatar>
        <KeyboardArrowDownRoundedIcon
          sx={{
            color: 'planx.textPrimary',
            transition: 'transform 0.2s',
            transform: menuOpen ? 'rotate(180deg)' : 'none',
          }}
        />
      </ButtonBase>

      <Menu
        anchorEl={menuAnchor}
        open={menuOpen}
        onClose={closeMenu}
        anchorOrigin={{ vertical: 'bottom', horizontal: 'right' }}
        transformOrigin={{ vertical: 'top', horizontal: 'right' }}
      >
        <Box sx={{ px: 2, py: 1 }}>
          <Typography sx={{ fontSize: 13, fontWeight: 600 }}>{user?.name}</Typography>
          <Typography sx={{ fontSize: 12, color: 'text.secondary' }}>{user?.email}</Typography>
          {organization && (
            <Typography sx={{ fontSize: 12, color: 'text.secondary', mt: 0.5 }}>
              {organization.name} · {roleLabels[organization.role]}
            </Typography>
          )}
        </Box>
        <Divider />
        {organizations.length > 1 && (
          <MenuItem onClick={switchOrganization}>
            <ListItemIcon>
              <SwapHorizRoundedIcon fontSize="small" />
            </ListItemIcon>
            Organisation wechseln
          </MenuItem>
        )}
        <MenuItem onClick={() => goTo(paths.profile)}>
          <ListItemIcon>
            <PersonRoundedIcon fontSize="small" />
          </ListItemIcon>
          Profil
        </MenuItem>
        {organization?.role === 'ADMIN' && (
          <MenuItem onClick={() => goTo(paths.benutzer)}>
            <ListItemIcon>
              <GroupRoundedIcon fontSize="small" />
            </ListItemIcon>
            Benutzer
          </MenuItem>
        )}
        <MenuItem onClick={() => goTo(paths.settings)}>
          <ListItemIcon>
            <SettingsRoundedIcon fontSize="small" />
          </ListItemIcon>
          Einstellungen
        </MenuItem>
        {/* Phones only: the "i" button has no room in the top bar */}
        <MenuItem onClick={() => goTo(paths.info)} sx={{ display: { xs: 'flex', sm: 'none' } }}>
          <ListItemIcon>
            <InfoOutlinedIcon fontSize="small" />
          </ListItemIcon>
          Info
        </MenuItem>
        <Divider />
        <MenuItem
          onClick={() => {
            closeMenu();
            void signOut();
          }}
        >
          <ListItemIcon>
            <LogoutRoundedIcon fontSize="small" />
          </ListItemIcon>
          Abmelden
        </MenuItem>
      </Menu>
    </>
  );
}
