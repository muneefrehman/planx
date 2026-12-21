import { useState } from 'react';
import { useNavigate } from 'react-router';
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
import { paths } from '@/app/paths';
import { useAuth } from '@/features/auth';

const circleSize = 39;

export default function ProfileMenu() {
  const { user, signOut } = useAuth();
  const navigate = useNavigate();
  const [menuAnchor, setMenuAnchor] = useState<HTMLElement | null>(null);
  const menuOpen = Boolean(menuAnchor);
  const closeMenu = () => setMenuAnchor(null);

  // Close the menu, then open the page
  const goTo = (path: string) => {
    closeMenu();
    navigate(path);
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
        </Box>
        <Divider />
        <MenuItem onClick={() => goTo(paths.profile)}>
          <ListItemIcon>
            <PersonRoundedIcon fontSize="small" />
          </ListItemIcon>
          Profil
        </MenuItem>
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
            signOut();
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
