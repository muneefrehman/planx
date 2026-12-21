import { useNavigate } from 'react-router';
import Stack from '@mui/material/Stack';
import Box from '@mui/material/Box';
import Typography from '@mui/material/Typography';
import ButtonBase from '@mui/material/ButtonBase';
import InputBase from '@mui/material/InputBase';
import Tooltip from '@mui/material/Tooltip';
import type { SxProps, Theme } from '@mui/material/styles';
import ColorModeSwitch from '@/app/theme/ColorModeSwitch';
import { paths } from '@/app/paths';
import ProfileMenu from './ProfileMenu';
import { usePageTitle } from './usePageTitle';

const circleSize = 39;

// The search box; extra styles (size, visibility) come in through `sx`
function SearchBox({ sx = [] }: { sx?: SxProps<Theme> }) {
  return (
    <Box
      sx={[
        {
          display: 'flex',
          alignItems: 'center',
          height: 39,
          px: 2.5,
          borderRadius: '15px',
          border: '1px solid',
          borderColor: 'planx.inputBorder',
          bgcolor: 'planx.inputBg',
        },
        ...(Array.isArray(sx) ? sx : [sx]),
      ]}
    >
      <InputBase
        placeholder="Search"
        inputProps={{ 'aria-label': 'Suchen' }}
        sx={{
          flex: 1,
          fontSize: { xs: 16, sm: 14 }, // 16px stops iPhones from zooming in
          color: 'planx.textPrimary',
          '& input::placeholder': { color: 'planx.textSecondary', opacity: 1 },
        }}
      />
    </Box>
  );
}

interface HeaderProps {
  subtitle?: string;
  title?: string; // Optional override; by default the title comes from the current route (router.tsx → handle.title)
}

export default function Header({ subtitle = 'Willkommen bei PlanX AZAV', title }: HeaderProps) {
  const navigate = useNavigate();
  const pageTitle = usePageTitle();

  return (
    <Stack
      sx={{
        width: '100%',
        maxWidth: { sm: '100%', md: '1700px' },
        gap: 2,
        pt: { xs: 0, sm: '15px' }, // tablet/desktop: aligned with the side menu's top
      }}
    >
      {/* Row 1: title block and actions */}
      <Stack direction="row" sx={{ alignItems: 'center', justifyContent: 'space-between', gap: 2 }}>
        <Box
          sx={{
            minWidth: 0,
            borderLeft: '1px solid',
            borderColor: 'planx.inputBorder',
            pl: 1.5,
          }}
        >
          <Typography
            sx={{
              fontSize: { xs: 14, sm: 16, md: 20 },
              fontWeight: 400,
              lineHeight: 1.3,
              color: 'planx.textPrimary',
            }}
          >
            {subtitle}
          </Typography>
          <Typography
            component="h1"
            sx={{
              fontSize: { xs: 24, md: 28 },
              fontWeight: 400,
              lineHeight: 1.3,
              color: 'planx.textPrimary',
            }}
          >
            {title ?? pageTitle}
          </Typography>
        </Box>

        {/* Actions (tablet and desktop; on phones they live in the top bar and drawer) */}
        <Stack
          direction="row"
          sx={{
            display: { xs: 'none', sm: 'flex' },
            alignItems: 'center',
            gap: 2,
            flexShrink: 0,
          }}
        >
          <SearchBox
            sx={{
              display: { xs: 'none', md: 'flex' },
              width: { md: 200, lg: 258 },
              mr: 1,
            }}
          />

          <ColorModeSwitch />

          <Tooltip title="Info">
            <ButtonBase
              aria-label="Info"
              onClick={() => navigate(paths.info)}
              sx={{
                width: circleSize,
                height: circleSize,
                borderRadius: '50%',
                border: '1px solid',
                borderColor: 'planx.inputBorder',
                bgcolor: 'planx.inputBg',
                color: 'planx.textPrimary',
                fontFamily: 'inherit',
                fontSize: 20,
                fontWeight: 800,
                '&:hover': { borderColor: 'planx.textPrimary' },
              }}
            >
              i
            </ButtonBase>
          </Tooltip>

          <ProfileMenu />
        </Stack>
      </Stack>

      {/* Row 2: full-width search on phones and tablets */}
      <SearchBox sx={{ display: { xs: 'flex', md: 'none' }, width: '100%' }} />
    </Stack>
  );
}
