import TextField from '@mui/material/TextField';
import type { TextFieldProps } from '@mui/material/TextField';

export default function FormField({ sx, slotProps, ...props }: TextFieldProps) {
  return (
    <TextField
      {...props}
      slotProps={{ ...slotProps, inputLabel: { shrink: true } }}
      sx={[
        {
          // 20px label + 4px gap = 24px. A button next to a field needs mt: '24px'.
          '& .MuiInputLabel-root': {
            position: 'static',
            transform: 'none',
            maxWidth: 'none',
            mb: '4px',
            fontSize: 14,
            lineHeight: '20px',
          },
        },
        ...(Array.isArray(sx) ? sx : [sx]),
      ]}
    />
  );
}
