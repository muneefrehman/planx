import type { ReactNode } from 'react';
import Box from '@mui/material/Box';
import Typography from '@mui/material/Typography';
import InputBase from '@mui/material/InputBase';

interface SignInFieldProps {
  id: string;
  label: string;
  icon: ReactNode;
  value: string;
  onChange: (value: string) => void;
  type?: string;
  placeholder?: string;
  autoComplete?: string;
  autoFocus?: boolean;
  endAdornment?: ReactNode; // e.g. the eye button
  errorText?: string;
}

const size = {
  height: 48,
  radius: 15,
  label: 14,
  text: 15,
  icon: 20,
};

export default function SignInField({
  id,
  label,
  icon,
  value,
  onChange,
  type = 'text',
  placeholder,
  autoComplete,
  autoFocus,
  endAdornment,
  errorText,
}: SignInFieldProps) {
  const error = Boolean(errorText);
  return (
    <Box>
      <Typography
        component="label"
        htmlFor={id}
        sx={{
          display: 'block',
          mb: 1,
          fontSize: size.label,
          color: 'planx.textPrimary',
        }}
      >
        {label}
      </Typography>

      {/* The border is on this wrapper, not on the input */}
      <Box
        sx={{
          height: size.height,
          display: 'flex',
          alignItems: 'center',
          gap: 1.5,
          px: 2,
          borderRadius: `${size.radius}px`,
          border: '1px solid',
          borderColor: error ? 'error.main' : 'planx.inputBorder',
          bgcolor: 'planx.inputBg',
          transition: 'border-color 150ms',
          '&:focus-within': {
            borderColor: error ? 'error.main' : 'planx.textPrimary',
          },
          '& svg': { fontSize: size.icon, color: 'planx.textSecondary' },
        }}
      >
        {icon}
        <InputBase
          id={id}
          type={type}
          value={value}
          onChange={(event) => onChange(event.target.value)}
          placeholder={placeholder}
          autoComplete={autoComplete}
          autoFocus={autoFocus}
          sx={(theme) => {
            const planx = (theme.vars || theme).palette.planx;
            return {
              flex: 1,
              fontSize: size.text,
              color: 'planx.textPrimary',
              '& input::placeholder': {
                color: planx.textSecondary,
                opacity: 1,
              },
              // Stops Chromium's yellow/blue autofill background
              '& input:-webkit-autofill': {
                WebkitBoxShadow: `0 0 0 100px ${planx.inputBg} inset`,
                WebkitTextFillColor: planx.textPrimary,
                caretColor: planx.textPrimary,
              },
            };
          }}
        />
        {endAdornment}
      </Box>
      {errorText && (
        <Typography sx={{ mt: 0.75, fontSize: 13, color: 'error.main' }}>{errorText}</Typography>
      )}
    </Box>
  );
}
