import Box from '@mui/material/Box';
import ButtonBase from '@mui/material/ButtonBase';
import { useColorScheme } from '@mui/material/styles';

type Mode = 'dark' | 'light';

const options: { value: Mode; label: string; title: string }[] = [
  { value: 'dark', label: 'D', title: 'Dunkler Modus' },
  { value: 'light', label: 'L', title: 'Heller Modus' },
];

export default function ColorModeSwitch() {
  const { mode, systemMode, setMode } = useColorScheme();

  // mode can be 'system'; then the OS decides. Fall back to dark.
  const current: Mode = (mode === 'system' ? systemMode : mode) ?? 'dark';

  return (
    <Box
      role="group"
      aria-label="Farbmodus"
      sx={{
        display: 'flex',
        alignItems: 'center',
        gap: '2px',
        width: 94,
        height: 38,
        p: '3px',
        borderRadius: '15px',
        border: '1px solid',
        borderColor: 'planx.inputBorder',
        bgcolor: 'planx.inputBg',
      }}
    >
      {options.map((option) => {
        const active = current === option.value;
        return (
          <ButtonBase
            key={option.value}
            onClick={() => setMode(option.value)}
            aria-pressed={active}
            title={option.title}
            sx={(theme) => {
              const planx = (theme.vars || theme).palette.planx;
              return {
                flex: 1,
                height: '100%',
                borderRadius: '12px',
                fontFamily: 'inherit',
                fontSize: 14,
                fontWeight: active ? 600 : 400,
                color: active ? planx.switchActiveText : planx.textPrimary,
                background: active ? planx.switchActiveBg : 'transparent',
                border: '1px solid',
                borderColor: active ? planx.switchActiveBorder : 'transparent',
              };
            }}
          >
            {option.label}
          </ButtonBase>
        );
      })}
    </Box>
  );
}
